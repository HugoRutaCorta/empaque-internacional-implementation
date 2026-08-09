from .services.scenario import ensure_scenario


def post_init_hook(env):
    ensure_scenario(env)

