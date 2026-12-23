"""Optional neural model integrations for Brain.

Importing this package does not import PyTorch, Transformers, or PEFT.
"""

__all__ = ["BertLargeEncoder", "ModelDependencyError"]


def __getattr__(name):
    if name in __all__:
        from .bert_encoder import BertLargeEncoder, ModelDependencyError
        return {"BertLargeEncoder": BertLargeEncoder, "ModelDependencyError": ModelDependencyError}[name]
    raise AttributeError(name)
