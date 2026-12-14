from mtl.config import load_config


def test_defaults():
    cfg = load_config({})
    assert cfg.port == 8080
    assert cfg.addr == "0.0.0.0"
    assert cfg.stm_api_key == ""


def test_repr_hides_key():
    cfg = load_config({"STM_API_KEY": " sekret "})
    assert "sekret" not in repr(cfg)
    assert cfg.stm_api_key == "sekret"
