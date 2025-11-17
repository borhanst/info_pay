from typing import Dict, Type

class StrategyFactory:
    """Central registry for extraction strategies"""
    
    _strategies: Dict[str, Type] = {}
    
    @classmethod
    def register(cls, strategy_class: Type):
        """Register a strategy class"""
        instance = strategy_class()
        site_name = instance.site_name
        cls._strategies[site_name] = strategy_class
        print(f"[Factory] Registered strategy: {site_name}")
    
    @classmethod
    def get_strategy(cls, site_name: str):
        """Get strategy instance by name"""
        if site_name not in cls._strategies:
            raise ValueError(
                f"No strategy for '{site_name}'. Available: {list(cls._strategies.keys())}"
            )
        return cls._strategies[site_name]()
    
    @classmethod
    def list_sites(cls):
        return list(cls._strategies.keys())
    




def register_strategy(cls):
    """
    Decorator to automatically register a strategy class with the factory.
    Place this before your strategy class definition.
    
    Usage:
        @register_strategy
        class MySiteStrategy(BaseExtractionStrategy):
            ...
    """
    StrategyFactory.register(cls)
    return cls

