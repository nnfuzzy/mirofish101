"""llm_env_for: LiteLLM "<provider>/<name>" -> the LLM_* env the OASIS runner scripts read."""

from app.services.simulation_runner import llm_env_for


def test_gemini_id_maps_to_openai_compat_endpoint():
    env = llm_env_for("gemini/gemini-3-flash-preview", {"GEMINI_API_KEY": "g-key"})
    assert env == {
        "LLM_MODEL_NAME": "gemini-3-flash-preview",
        "LLM_BASE_URL": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "LLM_API_KEY": "g-key",
    }


def test_gemini_falls_back_to_google_api_key():
    assert llm_env_for("gemini/gemini-2.5-flash", {"GOOGLE_API_KEY": "goog"})["LLM_API_KEY"] == "goog"


def test_openai_id_maps_to_api_openai_com():
    env = llm_env_for("openai/gpt-5.4", {"OPENAI_API_KEY": "o-key"})
    assert env["LLM_BASE_URL"] == "https://api.openai.com/v1"
    assert env["LLM_MODEL_NAME"] == "gpt-5.4"


def test_unknown_provider_or_missing_key_returns_empty():
    assert llm_env_for("ollama/llama3", {"OPENAI_API_KEY": "x"}) == {}
    assert llm_env_for("gemini/gemini-2.5-flash", {}) == {}
    assert llm_env_for("no-slash-at-all", {"OPENAI_API_KEY": "x"}) == {}


def test_explicit_llm_vars_win_over_translation():
    # Same merge rule as start_simulation: fill only keys the user left unset.
    env = {"GEMINI_API_KEY": "g-key", "LLM_MODEL_NAME": "gpt-4o-mini"}
    env.update({k: v for k, v in llm_env_for("gemini/gemini-2.5-flash", env).items() if not env.get(k)})
    assert env["LLM_MODEL_NAME"] == "gpt-4o-mini"
    assert env["LLM_BASE_URL"] == "https://generativelanguage.googleapis.com/v1beta/openai/"
