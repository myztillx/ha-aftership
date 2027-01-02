"""Tests for the Aftership config flow."""

import hashlib
from unittest.mock import AsyncMock

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ha_aftership.api import (
    AftershipApiClientAuthenticationError,
    AftershipApiClientCommunicationError,
)
from custom_components.ha_aftership.const import DEFAULT_NAME, DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.const import CONF_API_KEY
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

NEW_API_KEY = "asat_new_api_key_9876543210"
NEW_UNIQUE_ID = hashlib.sha256(NEW_API_KEY.encode()).hexdigest()


@pytest.mark.integration
@pytest.mark.usefixtures("mock_api")
async def test_user_flow_success(
    hass: HomeAssistant,
    api_key: str,
    api_key_unique_id: str,
) -> None:
    """Test successful user config flow creates an entry with hashed unique_id."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: f"  {api_key}  "},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == DEFAULT_NAME
    assert result["data"] == {CONF_API_KEY: api_key}
    assert result["result"] is not None
    assert result["result"].unique_id == api_key_unique_id


@pytest.mark.integration
@pytest.mark.parametrize(
    ("side_effect", "expected_error"),
    [
        pytest.param(AftershipApiClientAuthenticationError("bad key"), "invalid_auth", id="invalid-auth"),
        pytest.param(AftershipApiClientCommunicationError("timeout"), "cannot_connect", id="cannot-connect"),
        pytest.param(RuntimeError("boom"), "unknown", id="unknown"),
    ],
)
async def test_user_flow_errors_and_recovery(
    hass: HomeAssistant,
    mock_api: AsyncMock,
    api_key: str,
    side_effect: Exception,
    expected_error: str,
) -> None:
    """Test user config flow shows expected error and recovers on retry."""
    mock_api.async_test_connection.side_effect = side_effect

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )
    assert result["type"] is FlowResultType.FORM

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: api_key},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["errors"] == {"base": expected_error}

    mock_api.async_test_connection.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: api_key},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"] is not None
    assert result["result"].unique_id == hashlib.sha256(api_key.encode()).hexdigest()


@pytest.mark.integration
@pytest.mark.usefixtures("init_integration")
async def test_user_flow_already_configured(
    hass: HomeAssistant,
    api_key: str,
) -> None:
    """Test duplicate API key aborts with already_configured."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: api_key},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.integration
@pytest.mark.usefixtures("mock_api")
async def test_reconfigure_flow_success(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """Test reconfigure updates API key and unique_id cleanly."""
    result = await init_integration.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure"
    assert result["description_placeholders"] == {"name": DEFAULT_NAME}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert init_integration.data == {CONF_API_KEY: NEW_API_KEY}
    assert init_integration.unique_id == NEW_UNIQUE_ID


@pytest.mark.integration
@pytest.mark.usefixtures("mock_api")
async def test_reconfigure_flow_same_key_succeeds(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    api_key: str,
    api_key_unique_id: str,
) -> None:
    """Test reconfiguring with the same API key does not self-abort."""
    result = await init_integration.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: api_key},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert init_integration.data == {CONF_API_KEY: api_key}
    assert init_integration.unique_id == api_key_unique_id


@pytest.mark.integration
@pytest.mark.parametrize(
    ("side_effect", "expected_error"),
    [
        pytest.param(AftershipApiClientAuthenticationError("bad key"), "invalid_auth", id="invalid-auth"),
        pytest.param(AftershipApiClientCommunicationError("timeout"), "cannot_connect", id="cannot-connect"),
        pytest.param(RuntimeError("boom"), "unknown", id="unknown"),
    ],
)
async def test_reconfigure_flow_errors_and_recovery(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
    side_effect: Exception,
    expected_error: str,
) -> None:
    """Test reconfigure shows error on failure and recovers on retry."""
    result = await init_integration.start_reconfigure_flow(hass)
    mock_api.async_test_connection.side_effect = side_effect

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reconfigure"
    assert result["errors"] == {"base": expected_error}

    mock_api.async_test_connection.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert init_integration.data == {CONF_API_KEY: NEW_API_KEY}


@pytest.mark.integration
@pytest.mark.usefixtures("mock_api")
async def test_reconfigure_flow_duplicate_key_aborts(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """Test reconfiguring to another entry's API key aborts as already_configured."""
    other_entry = MockConfigEntry(
        domain=DOMAIN,
        title="Other Aftership",
        data={CONF_API_KEY: NEW_API_KEY},
        unique_id=NEW_UNIQUE_ID,
    )
    other_entry.add_to_hass(hass)

    result = await init_integration.start_reconfigure_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


@pytest.mark.integration
@pytest.mark.usefixtures("mock_api")
async def test_reauth_flow_success(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """Test reauth flow updates API key without exposing the secret in placeholders."""
    result = await init_integration.start_reauth_flow(hass)
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"
    assert result["description_placeholders"] == {"name": DEFAULT_NAME}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert init_integration.data == {CONF_API_KEY: NEW_API_KEY}
    assert init_integration.unique_id == NEW_UNIQUE_ID


@pytest.mark.integration
@pytest.mark.parametrize(
    ("side_effect", "expected_error"),
    [
        pytest.param(AftershipApiClientAuthenticationError("bad key"), "invalid_auth", id="invalid-auth"),
        pytest.param(AftershipApiClientCommunicationError("timeout"), "cannot_connect", id="cannot-connect"),
        pytest.param(RuntimeError("boom"), "unknown", id="unknown"),
    ],
)
async def test_reauth_flow_errors_and_recovery(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_api: AsyncMock,
    side_effect: Exception,
    expected_error: str,
) -> None:
    """Test reauth shows error on failure and recovers on retry."""
    result = await init_integration.start_reauth_flow(hass)
    mock_api.async_test_connection.side_effect = side_effect

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "reauth_confirm"
    assert result["errors"] == {"base": expected_error}

    mock_api.async_test_connection.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert init_integration.data == {CONF_API_KEY: NEW_API_KEY}


@pytest.mark.integration
@pytest.mark.usefixtures("mock_api")
async def test_reauth_flow_duplicate_key_aborts(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
) -> None:
    """Test reauthenticating with another entry's API key aborts as already_configured."""
    other_entry = MockConfigEntry(
        domain=DOMAIN,
        title="Other Aftership",
        data={CONF_API_KEY: NEW_API_KEY},
        unique_id=NEW_UNIQUE_ID,
    )
    other_entry.add_to_hass(hass)

    result = await init_integration.start_reauth_flow(hass)
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: NEW_API_KEY},
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
