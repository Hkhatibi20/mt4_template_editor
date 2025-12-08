"""
Data models for MT4 template structure.
"""

from typing import List, Dict, Optional, Any
from copy import deepcopy


class GraphicalObject:
    """Represents a graphical object in MT4 (lines, arrows, text, etc.)"""
    
    def __init__(self, obj_type: int, name: str, properties: Dict[str, str]):
        self.type = obj_type
        self.name = name
        self.properties = properties  # All key=value pairs
    
    def clone(self):
        """Create a deep copy of this object"""
        return GraphicalObject(self.type, self.name, deepcopy(self.properties))
    
    def get_property(self, key: str, default: Any = None) -> Any:
        """Get a property value"""
        return self.properties.get(key, default)
    
    def set_property(self, key: str, value: str):
        """Set a property value"""
        self.properties[key] = value
    
    def __repr__(self):
        return f"GraphicalObject(type={self.type}, name='{self.name}')"


class Expert:
    """Represents an Expert Advisor or indicator expert settings"""
    
    def __init__(self, name: str, flags: Optional[int] = None, window_num: Optional[int] = None):
        self.name = name
        self.flags = flags
        self.window_num = window_num
        self.inputs: Dict[str, str] = {}  # Input parameters
        self.properties: Dict[str, str] = {}  # Other properties
    
    def clone(self):
        """Create a deep copy of this expert"""
        expert = Expert(self.name, self.flags, self.window_num)
        expert.inputs = deepcopy(self.inputs)
        expert.properties = deepcopy(self.properties)
        return expert
    
    def get_input(self, key: str, default: Any = None) -> Any:
        """Get an input parameter value"""
        return self.inputs.get(key, default)
    
    def set_input(self, key: str, value: str):
        """Set an input parameter value"""
        self.inputs[key] = value
    
    def __repr__(self):
        return f"Expert(name='{self.name}', window={self.window_num}, inputs={len(self.inputs)})"


class Indicator:
    """Represents an indicator in a window"""
    
    def __init__(self, name: str):
        self.name = name
        self.expert: Optional[Expert] = None  # Indicator settings (stored as <expert> in .tpl)
        self.objects: List[GraphicalObject] = []  # Objects created by this indicator
        self.properties: Dict[str, str] = {}  # Draw settings, colors, etc.
    
    def clone(self):
        """Create a deep copy of this indicator"""
        indicator = Indicator(self.name)
        indicator.expert = self.expert.clone() if self.expert else None
        indicator.objects = [obj.clone() for obj in self.objects]
        indicator.properties = deepcopy(self.properties)
        return indicator
    
    def add_object(self, obj: GraphicalObject):
        """Add a graphical object to this indicator"""
        self.objects.append(obj)
    
    def remove_object(self, obj: GraphicalObject):
        """Remove a graphical object from this indicator"""
        if obj in self.objects:
            self.objects.remove(obj)
    
    def __repr__(self):
        expert_name = self.expert.name if self.expert else "None"
        return f"Indicator(name='{self.name}', expert='{expert_name}', objects={len(self.objects)})"


class Window:
    """Represents a chart window (main or sub-window)"""
    
    def __init__(self, window_num: int = 0, height: int = 100, fixed_height: int = 0):
        self.window_num = window_num
        self.height = height
        self.fixed_height = fixed_height
        self.indicators: List[Indicator] = []
        self.properties: Dict[str, str] = {}  # Other window properties
    
    def clone(self):
        """Create a deep copy of this window"""
        window = Window(self.window_num, self.height, self.fixed_height)
        window.indicators = [ind.clone() for ind in self.indicators]
        window.properties = deepcopy(self.properties)
        return window
    
    def add_indicator(self, indicator: Indicator):
        """Add an indicator to this window"""
        self.indicators.append(indicator)
    
    def remove_indicator(self, indicator: Indicator):
        """Remove an indicator from this window"""
        if indicator in self.indicators:
            self.indicators.remove(indicator)
    
    def get_indicator_by_name(self, name: str) -> Optional[Indicator]:
        """Find an indicator by name"""
        for indicator in self.indicators:
            if indicator.name == name:
                return indicator
        return None
    
    def is_empty(self) -> bool:
        """Check if window has no indicators"""
        return len(self.indicators) == 0
    
    def __repr__(self):
        return f"Window(num={self.window_num}, height={self.height}, indicators={len(self.indicators)})"


class Template:
    """Represents a complete MT4 template"""
    
    def __init__(self):
        self.chart_properties: Dict[str, str] = {}  # Chart-level properties (id, symbol, period, etc.)
        self.windows: List[Window] = []
        self.experts: List[Expert] = []  # Chart-level expert advisors
        self.chart_objects: List[GraphicalObject] = []  # Chart-level objects (not in indicators)
    
    def clone(self):
        """Create a deep copy of this template"""
        template = Template()
        template.chart_properties = deepcopy(self.chart_properties)
        template.windows = [win.clone() for win in self.windows]
        template.experts = [exp.clone() for exp in self.experts]
        template.chart_objects = [obj.clone() for obj in self.chart_objects]
        return template
    
    def add_window(self, window: Window):
        """Add a window to the template"""
        self.windows.append(window)
    
    def remove_window(self, window: Window):
        """Remove a window from the template"""
        if window in self.windows:
            self.windows.remove(window)
    
    def get_window(self, window_num: int) -> Optional[Window]:
        """Get a window by its number"""
        for window in self.windows:
            if window.window_num == window_num:
                return window
        return None
    
    def add_expert(self, expert: Expert):
        """Add a chart-level expert advisor"""
        self.experts.append(expert)
    
    def remove_expert(self, expert: Expert):
        """Remove an expert advisor"""
        if expert in self.experts:
            self.experts.remove(expert)
    
    def get_expert_by_name(self, name: str) -> Optional[Expert]:
        """Find an expert advisor by name"""
        for expert in self.experts:
            if expert.name == name:
                return expert
        return None
    
    def add_chart_object(self, obj: GraphicalObject):
        """Add a chart-level graphical object"""
        self.chart_objects.append(obj)
    
    def remove_chart_object(self, obj: GraphicalObject):
        """Remove a chart-level graphical object"""
        if obj in self.chart_objects:
            self.chart_objects.remove(obj)
    
    def get_all_indicators(self) -> List[tuple]:
        """Get all indicators from all windows with their window numbers"""
        result = []
        for window in self.windows:
            for indicator in window.indicators:
                result.append((window.window_num, indicator))
        return result
    
    def get_all_objects(self) -> List[GraphicalObject]:
        """Get all objects (chart-level and indicator-level)"""
        objects = list(self.chart_objects)
        for window in self.windows:
            for indicator in window.indicators:
                objects.extend(indicator.objects)
        return objects
    
    def clean_empty_windows(self):
        """Remove windows that have no indicators"""
        self.windows = [win for win in self.windows if not win.is_empty()]
    
    # Import/Merge Methods
    
    def merge_indicator(self, indicator: Indicator, target_window_num: int, 
                       conflict_strategy: str = 'skip') -> bool:
        """
        Merge an indicator from another template into this template.
        
        Args:
            indicator: Indicator to merge
            target_window_num: Window number to add the indicator to
            conflict_strategy: 'skip', 'rename', or 'override'
            
        Returns:
            bool: True if merged successfully, False if skipped
        """
        # Get or create target window
        target_window = self.get_window(target_window_num)
        if not target_window:
            target_window = Window(window_num=target_window_num)
            self.add_window(target_window)
        
        # Check for conflicts
        existing = target_window.get_indicator_by_name(indicator.name)
        
        if existing:
            if conflict_strategy == 'skip':
                return False
            elif conflict_strategy == 'rename':
                # Clone and rename
                new_indicator = indicator.clone()
                new_indicator.name = f"{indicator.name}_imported"
                target_window.add_indicator(new_indicator)
                return True
            elif conflict_strategy == 'override':
                # Remove existing and add new
                target_window.remove_indicator(existing)
                target_window.add_indicator(indicator.clone())
                return True
        else:
            # No conflict, just add
            target_window.add_indicator(indicator.clone())
            return True
        
        return False
    
    def merge_expert(self, expert: Expert, conflict_strategy: str = 'skip') -> bool:
        """
        Merge an expert advisor from another template into this template.
        
        Args:
            expert: Expert to merge
            conflict_strategy: 'skip', 'rename', or 'override'
            
        Returns:
            bool: True if merged successfully, False if skipped
        """
        # Check for conflicts
        existing = self.get_expert_by_name(expert.name)
        
        if existing:
            if conflict_strategy == 'skip':
                return False
            elif conflict_strategy == 'rename':
                # Clone and rename
                new_expert = expert.clone()
                new_expert.name = f"{expert.name}_imported"
                self.add_expert(new_expert)
                return True
            elif conflict_strategy == 'override':
                # Remove existing and add new
                self.remove_expert(existing)
                self.add_expert(expert.clone())
                return True
        else:
            # No conflict, just add
            self.add_expert(expert.clone())
            return True
        
        return False
    
    def merge_multiple(self, items: List[tuple], options: dict) -> dict:
        """
        Batch import multiple indicators and experts.
        
        Args:
            items: List of tuples (item_type, item, target_window) where:
                   - item_type: 'indicator' or 'expert'
                   - item: Indicator or Expert object
                   - target_window: window number (for indicators only)
            options: Dictionary with:
                - 'conflict_strategy': 'skip', 'rename', or 'override'
                
        Returns:
            dict: Statistics about the merge (imported, skipped, errors)
        """
        stats = {
            'imported': 0,
            'skipped': 0,
            'errors': 0
        }
        
        conflict_strategy = options.get('conflict_strategy', 'skip')
        
        for item_type, item, target_window in items:
            try:
                if item_type == 'indicator':
                    success = self.merge_indicator(item, target_window, conflict_strategy)
                    if success:
                        stats['imported'] += 1
                    else:
                        stats['skipped'] += 1
                elif item_type == 'expert':
                    success = self.merge_expert(item, conflict_strategy)
                    if success:
                        stats['imported'] += 1
                    else:
                        stats['skipped'] += 1
            except Exception:
                stats['errors'] += 1
        
        return stats
    
    def __repr__(self):
        return (f"Template(windows={len(self.windows)}, "
                f"experts={len(self.experts)}, "
                f"objects={len(self.chart_objects)})")
