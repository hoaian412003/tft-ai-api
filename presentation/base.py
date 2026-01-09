"""Base presentation layer for unified route and CLI command handling"""

import sys
from dataclasses import field
from functools import wraps
from flask import Blueprint, request, jsonify

# Registry to store all controllers
_controllers = {}


class Controller:
    """Base controller class that handles both HTTP routes and CLI commands"""
    
    def __init__(self, name):
        self.name = name
        self.blueprint = Blueprint(name, __name__, url_prefix=f'/{name}')
        self.commands = {}
    
    def action(self, route_name, methods=['GET', 'POST'], path_params=None):
        """Decorator to register both a route handler and CLI command"""
        def decorator(func):
            # Build endpoint with path parameters
            path_params_list = path_params or []
            if path_params_list:
                # Create route like /read/<int:video_id>
                param_parts = '/'.join([f'<int:{p}>' if p.endswith('_id') else f'<{p}>' for p in path_params_list])
                endpoint = f'/{route_name}/{param_parts}'
            else:
                endpoint = f'/{route_name}'
            
            @wraps(func)
            def route_wrapper(*args, **kwargs):
                # Merge path params, query params, and JSON body
                params = {}
                
                # Add path parameters
                for i, param_name in enumerate(path_params_list):
                    if i < len(args):
                        params[param_name] = args[i]
                
                # Add query parameters or JSON body
                if request.method == 'POST':
                    body_params = request.get_json() or {}
                    params.update(body_params)
                else:
                    query_params = request.args.to_dict()
                    params.update(query_params)
                
                # Also add any kwargs from Flask route
                params.update(kwargs)
                
                # Convert numeric strings to integers
                for key, value in params.items():
                    if isinstance(value, str):
                        try:
                            params[key] = int(value)
                        except (ValueError, TypeError):
                            pass
                
                try:
                    result = func(**params)
                    return jsonify({'success': True, 'data': result}), 200
                except Exception as e:
                    return jsonify({'success': False, 'error': str(e)}), 400
            
            self.blueprint.add_url_rule(endpoint, route_name, route_wrapper, methods=methods)
            
            # Register as CLI command with DTO middleware
            @wraps(func)
            def cli_wrapper(**kwargs):
                # Import app here to avoid circular imports
                from app import app
                
                with app.app_context():
                    try:
                        # Check if function has DTO class (from @args decorator)
                        dto_class = getattr(func, '_dto_class', None)
                        
                        if dto_class:
                            # Auto-parse kwargs into DTO
                            dto = dto_class.from_kwargs(**kwargs)
                            dto.validate()
                            # Call function with DTO as 'args' parameter
                            result = func(args=dto)
                        else:
                            # No DTO, pass kwargs directly
                            result = func(**kwargs)
                        
                        if result:
                            print(f"✓ Success: {result}")
                        return result
                    except Exception as e:
                        print(f"✗ Error: {str(e)}")
                        sys.exit(1)
            
            self.commands[route_name] = cli_wrapper
            
            return func
        
        return decorator
    
    def run_command(self, command_name, *args):
        """Execute a CLI command with argument parsing"""
        if command_name not in self.commands:
            print(f"✗ Error: Unknown command '{command_name}'")
            print(f"Available commands: {', '.join(self.commands.keys())}")
            sys.exit(1)
        
        # Parse arguments from command line format
        kwargs = self._parse_cli_args(args)
        
        return self.commands[command_name](**kwargs)
    
    def _parse_cli_args(self, args):
        """Parse key=value and --key=value arguments into a dictionary"""
        kwargs = {}
        for arg in args:
            # Handle --key=value format
            if arg.startswith('--'):
                arg = arg[2:]  # Remove --
            
            if '=' in arg:
                key, value = arg.split('=', 1)
                
                # Auto-detect type and convert
                # Try boolean
                if value.lower() in ('true', 'false'):
                    kwargs[key] = value.lower() == 'true'
                # Try integer
                elif value.isdigit() or (value.startswith('-') and value[1:].isdigit()):
                    kwargs[key] = int(value)
                # Try float
                elif '.' in value and value.replace('.', '', 1).replace('-', '', 1).isdigit():
                    kwargs[key] = float(value)
                # Keep as string
                else:
                    kwargs[key] = value
        return kwargs


def controller(name):
    """Decorator to create a controller that handles both routes and CLI commands"""
    def decorator(cls):
        # Create controller instance
        ctrl = Controller(name)
        
        # Store in registry
        _controllers[name] = ctrl
        
        # Instantiate the class and bind methods
        instance = cls()
        
        # Find all methods that should be actions
        for attr_name in dir(instance):
            attr = getattr(instance, attr_name)
            if callable(attr) and hasattr(attr, '_is_action'):
                # Get the action metadata
                route_name = getattr(attr, '_route_name', attr_name)
                methods = getattr(attr, '_methods', ['GET', 'POST'])
                
                # Get path params from DTO if @args is used
                dto_class = getattr(attr, '_dto_class', None)
                if dto_class and hasattr(dto_class, 'get_path_params'):
                    path_params = dto_class.get_path_params()
                else:
                    path_params = getattr(attr, '_path_params', None)
                
                # Register the action
                ctrl.action(route_name, methods, path_params)(attr)
        
        return cls
    
    return decorator


def action(route_name=None, methods=['GET', 'POST', 'PUT', 'DELETE']):
    """Decorator to mark a method as an action (both route and CLI command)"""
    def decorator(func):
        func._is_action = True
        func._route_name = route_name or func.__name__
        func._path_params = getattr(func, '_path_params', None)
        return func
    
    return decorator


def args(dto_class):
    """Decorator to specify DTO class for automatic argument parsing (middleware)"""
    def decorator(func):
        func._dto_class = dto_class
        return func
    
    return decorator


def path_param():
    """Decorator to mark a dataclass field as a path parameter"""
    return field(metadata={'source': 'path'})


def query_param():
    """Decorator to mark a dataclass field as a query parameter"""
    return field(metadata={'source': 'query'})


def body_param():
    """Decorator to mark a dataclass field as a body parameter"""
    return field(metadata={'source': 'body'})


def get_controller(name):
    """Get a controller by name"""
    return _controllers.get(name)


def get_all_controllers():
    """Get all registered controllers"""
    return _controllers


def register_all_blueprints(app):
    """Register all controller blueprints with the Flask app"""
    for name, ctrl in _controllers.items():
        app.register_blueprint(ctrl.blueprint)