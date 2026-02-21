import ast
import os
from analyzer.models import Report, GraphNode, GraphEdge
from analyzer.analyzers.base import BaseAnalyzer

class ObjectGraphAnalyzer(BaseAnalyzer):
    """
    Parses the AST of the target code to build a mental map (graph) 
    of object instantiations (Agents, Tools, LLMs) and the data 
    provided to them.
    """
    def __init__(self, entry_point: str = None):
        self.entry_point = entry_point

    def analyze(self, target_path: str, report: Report) -> None:
        if not os.path.isdir(target_path) and not target_path.endswith('.py'):
            return

        files_to_check = []
        if os.path.isfile(target_path):
            files_to_check.append(target_path)
        else:
            for root, _, files in os.walk(target_path):
                for f in files:
                    if f.endswith('.py'):
                        files_to_check.append(os.path.join(root, f))
                        
        # Filter strictly for the entry point to avoid cluttering the graph with the entire project
        if self.entry_point:
            files_to_check = [f for f in files_to_check if self.entry_point in f]

        nodes_dict = {}
        edges_list = []

        def add_node(node_id: str, label: str, group: str):
            if node_id not in nodes_dict:
                nodes_dict[node_id] = GraphNode(id=node_id, label=label, group=group)

        def add_edge(source: str, target: str, label: str = ""):
            edges_list.append(GraphEdge(source=source, target=target, label=label))

        for file_path in files_to_check:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    tree = ast.parse(f.read(), filename=file_path)

                for node in ast.walk(tree):
                    # We look for variable assignments like `component = ClassName(arg1=val, ...)`
                    if isinstance(node, ast.Assign):
                        # Get the target variable name if it's a simple name
                        if not node.targets or not isinstance(node.targets[0], ast.Name):
                            continue
                        
                        var_name = node.targets[0].id

                        # See if it's instantiating a class dynamically (Capitalized call)
                        if isinstance(node.value, ast.Call):
                            class_name = None
                            
                            # Handle direct instantiation: Component()
                            if isinstance(node.value.func, ast.Name):
                                class_name = node.value.func.id
                            # Handle module instantiation: module.Component()
                            elif isinstance(node.value.func, ast.Attribute):
                                class_name = node.value.func.attr
                                
                            # Convention: classes are PascalCase or Pascal_Case. 
                            # If it starts with lowercase, it's likely just a function call, skip.
                            if not class_name or class_name[0].islower():
                                continue

                            # Grouping is now dynamic based on the class suffix/prefix or default to "Component"
                            group_name = "Component"
                            name_lower = class_name.lower()
                            if 'agent' in name_lower:
                                group_name = "Agent"
                            elif 'model' in name_lower or 'llm' in name_lower or 'openai' in name_lower:
                                group_name = "Model"
                            elif 'tool' in name_lower:
                                group_name = "Tool"
                            elif 'config' in name_lower:
                                group_name = "Config"
                            elif 'client' in name_lower:
                                group_name = "Client"
                            elif 'parser' in name_lower:
                                group_name = "Parser"

                            # Register the main instantiated object node
                            add_node(var_name, f"{var_name}\\n({class_name})", group_name)

                            # Now map *any* args/kwargs passed into this generic object
                            # First keywords
                            for kw in node.value.keywords:
                                kw_name = kw.arg or "arg"
                                # If the argument passed is an existing variable
                                if isinstance(kw.value, ast.Name):
                                    arg_var = kw.value.id
                                    # Create a placeholder data/reference node
                                    add_node(arg_var, arg_var, "Data")
                                    # Create relationship: Data -> Object
                                    add_edge(arg_var, var_name, label=kw_name)
                                
                                # If the argument is a hardcoded string value
                                elif isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, str):
                                    val = kw.value.value
                                    if len(val) > 4: # Map any significant string kwargs
                                        data_node_id = f"str_{var_name}_{kw_name}"
                                        add_node(data_node_id, f"'{val[:8]}...'", "Data")
                                        add_edge(data_node_id, var_name, label=f"{kw_name}")
                            
                            # Then positional args
                            for i, arg in enumerate(node.value.args):
                                if isinstance(arg, ast.Name):
                                    arg_var = arg.id
                                    add_node(arg_var, arg_var, "Data")
                                    add_edge(arg_var, var_name, label=f"arg_{i}")
                                elif isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                                    val = arg.value
                                    if len(val) > 4:
                                        data_node_id = f"str_{var_name}_arg{i}"
                                        add_node(data_node_id, f"'{val[:8]}...'", "Data")
                                        add_edge(data_node_id, var_name, label=f"arg_{i}")

            except Exception:
                pass


        # Append discovered graph to the report
        report.graph_nodes.extend(list(nodes_dict.values()))
        report.graph_edges.extend(edges_list)
