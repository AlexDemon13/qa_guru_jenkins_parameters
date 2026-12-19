def test_environment(environment):
    print(f"environment={environment}")
    assert environment in {"dev", "stage", "prod"}
