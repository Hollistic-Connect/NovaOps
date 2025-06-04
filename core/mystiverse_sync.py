"""
NovaOps MystiVerse Project Sync Engine
Cross-checks all MystiConnect ventures and identifies synergy opportunities
"""

import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Set, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import networkx as nx

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('novaops.mystiverse_sync')

# MystiVerse projects
class MystiProject(Enum):
    MYSTICONNECT = "mysticonnect"
    MYSTILOUNGE = "mystilounge"
    MYSTIGROW = "mystigrow"
    MYSTIPROP = "mystiprop"
    MYSTIFESTIVAL = "mystifestival"
    MYSTIFARM = "mystifarm"

# Resource types
class ResourceType(Enum):
    HUMAN = "human"
    FINANCIAL = "financial"
    TECHNOLOGY = "technology"
    PHYSICAL = "physical"
    BRAND = "brand"
    CUSTOMER = "customer"
    KNOWLEDGE = "knowledge"

# Synergy types
class SynergyType(Enum):
    RESOURCE_SHARING = "resource_sharing"
    CROSS_PROMOTION = "cross_promotion"
    TECHNOLOGY_TRANSFER = "technology_transfer"
    CUSTOMER_OVERLAP = "customer_overlap"
    SUPPLY_CHAIN = "supply_chain"
    EVENT_COLLABORATION = "event_collaboration"
    BRAND_AMPLIFICATION = "brand_amplification"

# Project status
class ProjectStatus(Enum):
    CONCEPT = "concept"
    PLANNING = "planning"
    DEVELOPMENT = "development"
    ACTIVE = "active"
    SCALING = "scaling"
    MATURE = "mature"

@dataclass
class Project:
    """MystiVerse project information"""
    id: str
    name: MystiProject
    status: ProjectStatus
    description: str
    launch_date: Optional[datetime]
    team_size: int
    monthly_burn: float
    revenue: float
    resources: Dict[ResourceType, List[str]]
    dependencies: List[str]  # Other project IDs
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['name'] = self.name.value
        data['status'] = self.status.value
        if data['launch_date']:
            data['launch_date'] = data['launch_date'].isoformat()
        data['resources'] = {k.value: v for k, v in self.resources.items()}
        return data

@dataclass
class Resource:
    """Shared resource"""
    id: str
    name: str
    type: ResourceType
    owner_project: MystiProject
    shared_with: List[MystiProject]
    utilization: float  # 0-1
    cost: float
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['owner_project'] = self.owner_project.value
        data['shared_with'] = [p.value for p in self.shared_with]
        return data

@dataclass
class Synergy:
    """Synergy opportunity"""
    id: str
    type: SynergyType
    projects: List[MystiProject]
    description: str
    potential_value: float
    effort_required: str  # low, medium, high
    priority: int  # 1-10
    status: str  # identified, in_progress, implemented
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['type'] = self.type.value
        data['projects'] = [p.value for p in self.projects]
        data['created_at'] = self.created_at.isoformat()
        return data

@dataclass
class Integration:
    """Active integration between projects"""
    id: str
    name: str
    projects: List[MystiProject]
    type: str
    start_date: datetime
    metrics: Dict[str, float]
    active: bool
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['projects'] = [p.value for p in self.projects]
        data['start_date'] = self.start_date.isoformat()
        return data

class MystiVerseSync:
    """Main MystiVerse project synchronization engine"""
    
    def __init__(self):
        # Storage
        self.data_dir = Path("data/mystiverse")
        self.projects_file = self.data_dir / "projects.json"
        self.resources_file = self.data_dir / "resources.json"
        self.synergies_file = self.data_dir / "synergies.json"
        self.integrations_file = self.data_dir / "integrations.json"
        
        # State
        self.projects: Dict[str, Project] = {}
        self.resources: Dict[str, Resource] = {}
        self.synergies: Dict[str, Synergy] = {}
        self.integrations: Dict[str, Integration] = {}
        
        # Network graph for relationship analysis
        self.project_network = nx.Graph()
        
        # Initialize
        self._init_storage()
        self._load_data()
        self._seed_mystiverse_projects()
        self._build_network()
        
        logger.info("MystiVerseSync initialized")
    
    def _init_storage(self):
        """Initialize storage directories"""
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        for file in [self.projects_file, self.resources_file, self.synergies_file, self.integrations_file]:
            if not file.exists():
                file.write_text('{}')
    
    def _load_data(self):
        """Load MystiVerse data"""
        # Load projects
        try:
            with open(self.projects_file, 'r') as f:
                data = json.load(f)
                for project_id, project_data in data.items():
                    project_data['name'] = MystiProject(project_data['name'])
                    project_data['status'] = ProjectStatus(project_data['status'])
                    if project_data.get('launch_date'):
                        project_data['launch_date'] = datetime.fromisoformat(project_data['launch_date'])
                    # Convert resources
                    resources = {}
                    for res_type, res_list in project_data['resources'].items():
                        resources[ResourceType(res_type)] = res_list
                    project_data['resources'] = resources
                    self.projects[project_id] = Project(**project_data)
            logger.info(f"Loaded {len(self.projects)} projects")
        except Exception as e:
            logger.error(f"Failed to load projects: {e}")
        
        # Load resources
        try:
            with open(self.resources_file, 'r') as f:
                data = json.load(f)
                for resource_id, resource_data in data.items():
                    resource_data['type'] = ResourceType(resource_data['type'])
                    resource_data['owner_project'] = MystiProject(resource_data['owner_project'])
                    resource_data['shared_with'] = [MystiProject(p) for p in resource_data['shared_with']]
                    self.resources[resource_id] = Resource(**resource_data)
            logger.info(f"Loaded {len(self.resources)} resources")
        except Exception as e:
            logger.error(f"Failed to load resources: {e}")
        
        # Load synergies
        try:
            with open(self.synergies_file, 'r') as f:
                data = json.load(f)
                for synergy_id, synergy_data in data.items():
                    synergy_data['type'] = SynergyType(synergy_data['type'])
                    synergy_data['projects'] = [MystiProject(p) for p in synergy_data['projects']]
                    synergy_data['created_at'] = datetime.fromisoformat(synergy_data['created_at'])
                    self.synergies[synergy_id] = Synergy(**synergy_data)
            logger.info(f"Loaded {len(self.synergies)} synergies")
        except Exception as e:
            logger.error(f"Failed to load synergies: {e}")
    
    def _save_projects(self):
        """Save projects to storage"""
        try:
            data = {project_id: project.to_dict() for project_id, project in self.projects.items()}
            with open(self.projects_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save projects: {e}")
    
    def _save_resources(self):
        """Save resources to storage"""
        try:
            data = {resource_id: resource.to_dict() for resource_id, resource in self.resources.items()}
            with open(self.resources_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save resources: {e}")
    
    def _save_synergies(self):
        """Save synergies to storage"""
        try:
            data = {synergy_id: synergy.to_dict() for synergy_id, synergy in self.synergies.items()}
            with open(self.synergies_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save synergies: {e}")
    
    def _seed_mystiverse_projects(self):
        """Seed initial MystiVerse projects if they don't exist"""
        if self.projects:
            return
        
        project_data = {
            MystiProject.MYSTICONNECT: {
                'status': ProjectStatus.ACTIVE,
                'description': "Sacred technology platform bridging mystical and digital realms",
                'team_size': 10,
                'monthly_burn': 50000,
                'revenue': 40000,
                'resources': {
                    ResourceType.TECHNOLOGY: ["ANONOVA AI", "Sacred App Platform"],
                    ResourceType.BRAND: ["MystiConnect Brand", "Sacred Technology IP"],
                    ResourceType.CUSTOMER: ["10K+ Sacred Innovators"]
                }
            },
            MystiProject.MYSTILOUNGE: {
                'status': ProjectStatus.PLANNING,
                'description': "Physical sacred spaces for community gathering and healing",
                'team_size': 5,
                'monthly_burn': 30000,
                'revenue': 0,
                'resources': {
                    ResourceType.PHYSICAL: ["Denver Location", "Sacred Space Design"],
                    ResourceType.BRAND: ["MystiLounge Experience"]
                }
            },
            MystiProject.MYSTIGROW: {
                'status': ProjectStatus.DEVELOPMENT,
                'description': "Sacred agriculture and mushroom cultivation",
                'team_size': 3,
                'monthly_burn': 20000,
                'revenue': 15000,
                'resources': {
                    ResourceType.KNOWLEDGE: ["Mycology Expertise", "Growing Protocols"],
                    ResourceType.PHYSICAL: ["Grow Facilities", "Equipment"]
                }
            },
            MystiProject.MYSTIFESTIVAL: {
                'status': ProjectStatus.CONCEPT,
                'description': "Transformational festival celebrating consciousness evolution",
                'team_size': 2,
                'monthly_burn': 10000,
                'revenue': 0,
                'resources': {
                    ResourceType.BRAND: ["Festival Brand", "Event Experience"],
                    ResourceType.HUMAN: ["Event Planning Team"]
                }
            }
        }
        
        for project_name, data in project_data.items():
            self.create_project(
                name=project_name,
                status=data['status'],
                description=data['description'],
                team_size=data['team_size'],
                monthly_burn=data['monthly_burn'],
                revenue=data['revenue'],
                resources=data['resources']
            )
    
    def _build_network(self):
        """Build network graph of project relationships"""
        self.project_network.clear()
        
        # Add nodes
        for project in self.projects.values():
            self.project_network.add_node(project.name.value, 
                                         data=project,
                                         size=project.team_size,
                                         burn=project.monthly_burn)
        
        # Add edges based on resource sharing
        for resource in self.resources.values():
            if resource.shared_with:
                for shared_project in resource.shared_with:
                    self.project_network.add_edge(
                        resource.owner_project.value,
                        shared_project.value,
                        weight=resource.utilization,
                        resource=resource.name
                    )
        
        # Add edges based on active integrations
        for integration in self.integrations.values():
            if integration.active and len(integration.projects) >= 2:
                for i in range(len(integration.projects) - 1):
                    self.project_network.add_edge(
                        integration.projects[i].value,
                        integration.projects[i+1].value,
                        integration=integration.name
                    )
    
    def create_project(self, name: Union[str, MystiProject], status: Union[str, ProjectStatus],
                      description: str, team_size: int, monthly_burn: float,
                      revenue: float = 0, resources: Optional[Dict[ResourceType, List[str]]] = None,
                      launch_date: Optional[datetime] = None) -> Project:
        """Create or update a MystiVerse project"""
        # Convert types
        if isinstance(name, str):
            name = MystiProject(name)
        if isinstance(status, str):
            status = ProjectStatus(status)
        
        # Check if project exists
        existing = next((p for p in self.projects.values() if p.name == name), None)
        if existing:
            # Update existing
            existing.status = status
            existing.team_size = team_size
            existing.monthly_burn = monthly_burn
            existing.revenue = revenue
            self._save_projects()
            return existing
        
        # Create new project
        project = Project(
            id=f"proj_{name.value}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            name=name,
            status=status,
            description=description,
            launch_date=launch_date,
            team_size=team_size,
            monthly_burn=monthly_burn,
            revenue=revenue,
            resources=resources or {},
            dependencies=[],
            metadata={}
        )
        
        # Store project
        self.projects[project.id] = project
        self._save_projects()
        
        # Update network
        self._build_network()
        
        logger.info(f"Created project: {project.id} - {name.value}")
        return project
    
    def identify_synergies(self) -> List[Synergy]:
        """Identify potential synergy opportunities"""
        new_synergies = []
        
        # Check all project pairs
        project_list = list(self.projects.values())
        for i in range(len(project_list)):
            for j in range(i + 1, len(project_list)):
                proj1 = project_list[i]
                proj2 = project_list[j]
                
                # Resource sharing opportunities
                shared_resources = self._find_shareable_resources(proj1, proj2)
                if shared_resources:
                    synergy = self._create_synergy(
                        type=SynergyType.RESOURCE_SHARING,
                        projects=[proj1.name, proj2.name],
                        description=f"Share {', '.join(shared_resources)} between projects",
                        potential_value=min(proj1.monthly_burn, proj2.monthly_burn) * 0.1,
                        effort_required="low"
                    )
                    new_synergies.append(synergy)
                
                # Customer overlap
                if (ResourceType.CUSTOMER in proj1.resources and 
                    ResourceType.CUSTOMER in proj2.resources):
                    synergy = self._create_synergy(
                        type=SynergyType.CUSTOMER_OVERLAP,
                        projects=[proj1.name, proj2.name],
                        description="Cross-promote to shared customer base",
                        potential_value=(proj1.revenue + proj2.revenue) * 0.15,
                        effort_required="medium"
                    )
                    new_synergies.append(synergy)
                
                # Event collaboration (if one is festival)
                if (proj1.name == MystiProject.MYSTIFESTIVAL or 
                    proj2.name == MystiProject.MYSTIFESTIVAL):
                    synergy = self._create_synergy(
                        type=SynergyType.EVENT_COLLABORATION,
                        projects=[proj1.name, proj2.name],
                        description="Integrate offerings at festival for brand amplification",
                        potential_value=50000,
                        effort_required="high"
                    )
                    new_synergies.append(synergy)
        
        # Technology transfer opportunities
        tech_projects = [p for p in project_list 
                        if ResourceType.TECHNOLOGY in p.resources]
        non_tech_projects = [p for p in project_list 
                           if ResourceType.TECHNOLOGY not in p.resources]
        
        for tech_proj in tech_projects:
            for non_tech in non_tech_projects:
                synergy = self._create_synergy(
                    type=SynergyType.TECHNOLOGY_TRANSFER,
                    projects=[tech_proj.name, non_tech.name],
                    description=f"Apply {tech_proj.name.value} technology to enhance {non_tech.name.value}",
                    potential_value=non_tech.monthly_burn * 0.2,
                    effort_required="medium"
                )
                new_synergies.append(synergy)
        
        return new_synergies
    
    def _find_shareable_resources(self, proj1: Project, proj2: Project) -> List[str]:
        """Find resources that could be shared between projects"""
        shareable = []
        
        # Check technology resources
        if ResourceType.TECHNOLOGY in proj1.resources:
            for tech in proj1.resources[ResourceType.TECHNOLOGY]:
                if "AI" in tech or "Platform" in tech:
                    shareable.append(tech)
        
        # Check brand resources
        if (ResourceType.BRAND in proj1.resources and 
            ResourceType.BRAND in proj2.resources):
            shareable.append("Brand synergy")
        
        # Check human resources
        if proj1.team_size > 5 and proj2.team_size < 3:
            shareable.append("Team expertise")
        
        return shareable
    
    def _create_synergy(self, type: SynergyType, projects: List[MystiProject],
                       description: str, potential_value: float,
                       effort_required: str) -> Synergy:
        """Create a synergy opportunity"""
        # Check if similar synergy exists
        for existing in self.synergies.values():
            if (existing.type == type and 
                set(existing.projects) == set(projects) and
                existing.status != "implemented"):
                return existing
        
        # Create new synergy
        synergy = Synergy(
            id=f"syn_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.synergies)}",
            type=type,
            projects=projects,
            description=description,
            potential_value=potential_value,
            effort_required=effort_required,
            priority=self._calculate_priority(potential_value, effort_required),
            status="identified",
            created_at=datetime.now()
        )
        
        # Store synergy
        self.synergies[synergy.id] = synergy
        self._save_synergies()
        
        return synergy
    
    def _calculate_priority(self, value: float, effort: str) -> int:
        """Calculate priority score (1-10)"""
        # Value score
        if value > 100000:
            value_score = 10
        elif value > 50000:
            value_score = 7
        elif value > 20000:
            value_score = 5
        else:
            value_score = 3
        
        # Effort modifier
        effort_modifier = {"low": 1.5, "medium": 1.0, "high": 0.7}
        
        return min(10, int(value_score * effort_modifier.get(effort, 1.0)))
    
    def create_integration(self, name: str, projects: List[Union[str, MystiProject]],
                          type: str, metrics: Optional[Dict[str, float]] = None) -> Integration:
        """Create an active integration between projects"""
        # Convert project names
        projects = [MystiProject(p) if isinstance(p, str) else p for p in projects]
        
        # Create integration
        integration = Integration(
            id=f"int_{datetime.now().strftime('%Y%m%d%H%M%S')}_{len(self.integrations)}",
            name=name,
            projects=projects,
            type=type,
            start_date=datetime.now(),
            metrics=metrics or {},
            active=True
        )
        
        # Store integration
        self.integrations[integration.id] = integration
        
        # Update network
        self._build_network()
        
        logger.info(f"Created integration: {integration.id} - {name}")
        return integration
    
    def find_duplication(self) -> List[Dict[str, Any]]:
        """Find resource duplication across projects"""
        duplications = []
        
        # Check for similar resources
        resource_map = {}
        for project in self.projects.values():
            for res_type, resources in project.resources.items():
                for resource in resources:
                    key = f"{res_type.value}:{resource.lower()}"
                    if key not in resource_map:
                        resource_map[key] = []
                    resource_map[key].append(project.name)
        
        # Find duplicates
        for resource_key, projects in resource_map.items():
            if len(projects) > 1:
                res_type, res_name = resource_key.split(':')
                duplications.append({
                    'resource': res_name,
                    'type': res_type,
                    'projects': [p.value for p in projects],
                    'potential_savings': len(projects) * 5000  # Rough estimate
                })
        
        return duplications
    
    def calculate_ecosystem_health(self) -> Dict[str, Any]:
        """Calculate overall MystiVerse ecosystem health"""
        health = {
            'total_projects': len(self.projects),
            'active_projects': sum(1 for p in self.projects.values() 
                                 if p.status in [ProjectStatus.ACTIVE, ProjectStatus.SCALING]),
            'total_team_size': sum(p.team_size for p in self.projects.values()),
            'total_burn_rate': sum(p.monthly_burn for p in self.projects.values()),
            'total_revenue': sum(p.revenue for p in self.projects.values()),
            'burn_multiple': 0,
            'resource_efficiency': 0,
            'integration_score': 0,
            'synergy_capture_rate': 0
        }
        
        # Calculate burn multiple
        if health['total_revenue'] > 0:
            health['burn_multiple'] = health['total_burn_rate'] / health['total_revenue']
        
        # Calculate resource efficiency
        total_resources = sum(len(resources) for p in self.projects.values() 
                            for resources in p.resources.values())
        shared_resources = len([r for r in self.resources.values() if r.shared_with])
        if total_resources > 0:
            health['resource_efficiency'] = shared_resources / total_resources
        
        # Calculate integration score
        possible_connections = len(self.projects) * (len(self.projects) - 1) / 2
        actual_connections = self.project_network.number_of_edges()
        if possible_connections > 0:
            health['integration_score'] = actual_connections / possible_connections
        
        # Calculate synergy capture rate
        identified_synergies = len(self.synergies)
        implemented_synergies = sum(1 for s in self.synergies.values() 
                                  if s.status == "implemented")
        if identified_synergies > 0:
            health['synergy_capture_rate'] = implemented_synergies / identified_synergies
        
        return health
    
    def generate_sync_report(self) -> Dict[str, Any]:
        """Generate comprehensive MystiVerse sync report"""
        report = {
            'generated_at': datetime.now().isoformat(),
            'ecosystem_health': self.calculate_ecosystem_health(),
            'projects': {},
            'synergies': {
                'identified': [],
                'in_progress': [],
                'implemented': [],
                'total_potential_value': 0
            },
            'integrations': {
                'active': [],
                'total': len(self.integrations)
            },
            'duplications': self.find_duplication(),
            'recommendations': []
        }
        
        # Project details
        for project in self.projects.values():
            report['projects'][project.name.value] = {
                'status': project.status.value,
                'team_size': project.team_size,
                'burn_rate': project.monthly_burn,
                'revenue': project.revenue,
                'efficiency': project.revenue / project.monthly_burn if project.monthly_burn > 0 else 0
            }
        
        # Synergy analysis
        for synergy in self.synergies.values():
            category = synergy.status
            if category == "identified":
                report['synergies']['identified'].append({
                    'description': synergy.description,
                    'value': synergy.potential_value,
                    'priority': synergy.priority
                })
            elif category == "in_progress":
                report['synergies']['in_progress'].append(synergy.description)
            elif category == "implemented":
                report['synergies']['implemented'].append(synergy.description)
            
            report['synergies']['total_potential_value'] += synergy.potential_value
        
        # Active integrations
        for integration in self.integrations.values():
            if integration.active:
                report['integrations']['active'].append({
                    'name': integration.name,
                    'projects': [p.value for p in integration.projects],
                    'metrics': integration.metrics
                })
        
        # Generate recommendations
        report['recommendations'] = self._generate_recommendations(report)
        
        return report
    
    def _generate_recommendations(self, report: Dict[str, Any]) -> List[str]:
        """Generate strategic recommendations"""
        recommendations = []
        
        # Based on burn multiple
        burn_multiple = report['ecosystem_health']['burn_multiple']
        if burn_multiple > 2:
            recommendations.append("Critical: Burn rate exceeds revenue by 2x - immediate cost reduction needed")
        elif burn_multiple > 1.5:
            recommendations.append("Warning: High burn multiple - focus on revenue growth or cost optimization")
        
        # Based on resource efficiency
        efficiency = report['ecosystem_health']['resource_efficiency']
        if efficiency < 0.2:
            recommendations.append("Increase resource sharing - only 20% of resources are shared")
        
        # Based on synergies
        if report['synergies']['identified']:
            top_synergy = max(report['synergies']['identified'], key=lambda x: x['priority'])
            recommendations.append(f"Implement high-priority synergy: {top_synergy['description']}")
        
        # Based on duplications
        if len(report['duplications']) > 3:
            recommendations.append("Consolidate duplicated resources across projects")
        
        # Based on project status
        concept_projects = sum(1 for p in self.projects.values() 
                             if p.status == ProjectStatus.CONCEPT)
        if concept_projects > 2:
            recommendations.append("Focus on executing current projects before starting new concepts")
        
        return recommendations

# Singleton instance
_mystiverse_sync_instance = None

def get_mystiverse_sync() -> MystiVerseSync:
    """Get the singleton MystiVerseSync instance"""
    global _mystiverse_sync_instance
    if _mystiverse_sync_instance is None:
        _mystiverse_sync_instance = MystiVerseSync()
    return _mystiverse_sync_instance

# Test functionality
def main():
    """Test the MystiVerse sync engine"""
    sync = get_mystiverse_sync()
    
    # Identify synergies
    print("\n🔄 Identifying Synergies...")
    synergies = sync.identify_synergies()
    for synergy in synergies[:3]:
        print(f"  - {synergy.description}")
        print(f"    Value: ${synergy.potential_value:,.0f} | Priority: {synergy.priority}/10")
    
    # Check duplications
    print("\n🔍 Resource Duplications:")
    duplications = sync.find_duplication()
    for dup in duplications:
        print(f"  - {dup['resource']} duplicated in {len(dup['projects'])} projects")
    
    # Create test integration
    integration = sync.create_integration(
        name="Lounge-Festival Partnership",
        projects=[MystiProject.MYSTILOUNGE, MystiProject.MYSTIFESTIVAL],
        type="venue_sharing",
        metrics={'cost_savings': 20000, 'brand_reach': 5000}
    )
    
    # Calculate ecosystem health
    print("\n💚 Ecosystem Health:")
    health = sync.calculate_ecosystem_health()
    print(f"  Total Projects: {health['total_projects']} ({health['active_projects']} active)")
    print(f"  Total Team: {health['total_team_size']} people")
    print(f"  Burn Rate: ${health['total_burn_rate']:,.0f}/month")
    print(f"  Revenue: ${health['total_revenue']:,.0f}/month")
    print(f"  Resource Efficiency: {health['resource_efficiency']:.1%}")
    print(f"  Integration Score: {health['integration_score']:.1%}")
    
    # Generate report
    print("\n📊 MystiVerse Sync Report:")
    report = sync.generate_sync_report()
    print(f"  Total Synergy Value: ${report['synergies']['total_potential_value']:,.0f}")
    print(f"  Active Integrations: {len(report['integrations']['active'])}")
    print(f"\n  Top Recommendations:")
    for rec in report['recommendations'][:3]:
        print(f"    - {rec}")

if __name__ == "__main__":
    main() 