# backend/app/services/agentic_service.py
import asyncio
import logging
from typing import List, Dict, Any
from app.models.drone import DroneConfig
from app.services.real_crawler import RealCrawler

logger = logging.getLogger(__name__)

class AgenticDroneService:
    def __init__(self):
        self.crawler = RealCrawler()
        logger.info("🤖 Agentic Drone Service Started")

    async def configure_drone(self, config: DroneConfig) -> Dict[str, Any]:
        """Main agentic configuration workflow"""
        logger.info(f"Starting configuration for {config.drone_type} drone")
        
        try:
            # Step 1: Generate search queries
            queries = self.generate_queries(config)
            
            # Step 2: Run crawlers in parallel
            crawler_tasks = []
            for query in queries:
                crawler_tasks.append(self.crawler.crawl_amazon(query))
                crawler_tasks.append(self.crawler.crawl_banggood(query))
            
            results = await asyncio.gather(*crawler_tasks, return_exceptions=True)
            
            # Step 3: Process results
            all_components = []
            for result in results:
                if isinstance(result, list):
                    all_components.extend(result)
            
            # Step 4: Filter and organize components
            filtered_components = self.filter_components(all_components, config)
            
            # Step 5: Create configurations
            configurations = self.create_configurations(filtered_components, config)
            
            return {
                "success": True,
                "configurations": configurations,
                "total_components_found": len(all_components),
                "message": f"Found {len(configurations)} optimized configurations"
            }
            
        except Exception as e:
            logger.error(f"Configuration error: {e}")
            return {
                "success": False,
                "error": str(e),
                "configurations": []
            }

    def generate_queries(self, config: DroneConfig) -> List[str]:
        """Generate search queries based on drone type"""
        base_queries = [
            f"{config.drone_type} drone motor",
            f"{config.drone_type} drone battery", 
            f"{config.drone_type} drone propeller",
            f"{config.drone_type} FPV camera",
            f"{config.drone_type} drone frame"
        ]
        
        if config.budget > 500:
            base_queries.append(f"professional {config.drone_type} drone")
        else:
            base_queries.append(f"beginner {config.drone_type} drone")
            
        return base_queries

    def filter_components(self, components: List[Dict], config: DroneConfig) -> List[Dict]:
        """Filter components based on budget and requirements"""
        filtered = []
        
        for comp in components:
            # Budget filter
            if comp['price'] > config.budget * 0.3:  # No single component > 30% of budget
                continue
                
            # Basic quality filter
            if comp['price'] < 5:  # Too cheap, probably not real
                continue
                
            filtered.append(comp)
            
        return filtered

    def create_configurations(self, components: List[Dict], config: DroneConfig) -> List[Dict]:
        """Create multiple configuration options"""
        configs = []
        
        # Group by type
        by_type = {}
        for comp in components:
            comp_type = comp['type']
            if comp_type not in by_type:
                by_type[comp_type] = []
            by_type[comp_type].append(comp)
        
        # Strategy 1: Budget-focused
        budget_config = self.build_configuration(by_type, config, "budget")
        if budget_config:
            configs.append(budget_config)
        
        # Strategy 2: Balanced
        balanced_config = self.build_configuration(by_type, config, "balanced") 
        if balanced_config:
            configs.append(balanced_config)
            
        # Strategy 3: Performance-focused
        performance_config = self.build_configuration(by_type, config, "performance")
        if performance_config:
            configs.append(performance_config)
            
        return configs

    def build_configuration(self, components_by_type: Dict, config: DroneConfig, strategy: str) -> Dict:
        """Build a specific configuration strategy"""
        selected_components = []
        total_price = 0
        
        essential_types = ['motor', 'battery', 'propeller', 'frame']
        
        for comp_type in essential_types:
            if comp_type not in components_by_type or not components_by_type[comp_type]:
                continue
                
            components = components_by_type[comp_type]
            
            if strategy == "budget":
                # Pick cheapest
                component = min(components, key=lambda x: x['price'])
            elif strategy == "performance":
                # Pick highest rated (assume rating correlates with performance)
                component = max(components, key=lambda x: x.get('rating', 0))
            else:  # balanced
                # Pick mid-range
                sorted_comps = sorted(components, key=lambda x: x['price'])
                if len(sorted_comps) >= 3:
                    component = sorted_comps[len(sorted_comps) // 2]
                else:
                    component = sorted_comps[0] if sorted_comps else None
            
            if component and (total_price + component['price']) <= config.budget:
                selected_components.append(component)
                total_price += component['price']
        
        if len(selected_components) >= 3:  # Need at least 3 essential components
            return {
                'name': f'{strategy.title()} {config.drone_type.title()} Build',
                'strategy': strategy,
                'total_price': round(total_price, 2),
                'components': selected_components,
                'budget_utilization': round((total_price / config.budget) * 100, 1),
                'component_count': len(selected_components)
            }
        
        return None
