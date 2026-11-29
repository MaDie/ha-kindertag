"""Config flow for Kindertag."""

from homeassistant.config_entries import ConfigFlow

from .const import DOMAIN


class KindertagConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up the single Kindertag hub."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            return self.async_create_entry(title="Kindertag", data={})
        return self.async_show_form(step_id="user")
