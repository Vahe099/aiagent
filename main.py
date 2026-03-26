import sys

from interface_adapters.cli import cli
from interface_adapters.config_loader import EnvLLMConfig, JsonConfigLoader

AGENT_CONFIG_PATH = "agent.json"
ENV_PATH = ".env"


def build_gateway(env_config: EnvLLMConfig):
    provider = env_config.get_provider()
    if provider == "openai":
        from interface_adapters.openai_gateway import OpenAIGateway
        return OpenAIGateway(**env_config.get_openai_kwargs())
    elif provider == "anthropic":
        from interface_adapters.anthropic_gateway import AnthropicGateway
        return AnthropicGateway(**env_config.get_anthropic_kwargs())
    else:
        raise ValueError(f"Unknown LLM_PROVIDER '{provider}'. Must be 'openai' or 'anthropic'.")


def main() -> None:
    try:
        agent_config = JsonConfigLoader(AGENT_CONFIG_PATH).load_agent_config()
        env_config = EnvLLMConfig(ENV_PATH)
        llm_gateway = build_gateway(env_config)
    except FileNotFoundError as exc:
        print(f"Startup error (FileNotFoundError): {exc}", file=sys.stderr)
        sys.exit(1)
    except EnvironmentError as exc:
        print(f"Startup error (EnvironmentError): {exc}", file=sys.stderr)
        sys.exit(1)
    except ValueError as exc:
        print(f"Startup error (ValueError): {exc}", file=sys.stderr)
        sys.exit(1)

    cli(obj={"agent_config": agent_config, "llm_gateway": llm_gateway})


if __name__ == "__main__":
    main()
