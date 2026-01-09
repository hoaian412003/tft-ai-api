from dataclasses import dataclass, fields, MISSING
from typing import Any, Dict, get_type_hints


@dataclass
class BaseDTO:
    """Base class for all DTOs with common functionality"""
    
    def validate(self):
        """
        Validate the DTO fields.
        Override this method in child classes for custom validation.
        """
        # Get all fields and their types
        for field in fields(self):
            value = getattr(self, field.name)
            
            # Check if required field is None (field has no default if both are MISSING)
            has_default = field.default is not MISSING or field.default_factory is not MISSING
            if value is None and not has_default:
                raise ValueError(f"{field.name} is required")
    
    @classmethod
    def from_kwargs(cls, **kwargs):
        """
        Create DTO instance from kwargs, automatically extracting relevant fields
        based on dataclass field definitions and their metadata.
        """
        # Get all field names from the dataclass
        field_names = {f.name for f in fields(cls)}
        
        # Extract only the fields that belong to this DTO
        init_params = {}
        for field_obj in fields(cls):
            field_name = field_obj.name
            
            # Get value from kwargs if exists
            if field_name in kwargs:
                init_params[field_name] = kwargs[field_name]
            # Use default value if field has one and no value provided
            elif field_obj.default is not MISSING:
                init_params[field_name] = field_obj.default
            elif field_obj.default_factory is not MISSING:
                init_params[field_name] = field_obj.default_factory()
        
        return cls(**init_params)
    
    @classmethod
    def get_path_params(cls):
        """Get list of field names that are marked as path parameters"""
        path_params = []
        for field_obj in fields(cls):
            if field_obj.metadata.get('source') == 'path':
                path_params.append(field_obj.name)
        return path_params
    
    @classmethod
    def get_query_params(cls):
        """Get list of field names that are marked as query parameters"""
        query_params = []
        for field_obj in fields(cls):
            if field_obj.metadata.get('source') == 'query':
                query_params.append(field_obj.name)
        return query_params
    
    @classmethod
    def get_body_params(cls):
        """Get list of field names that are marked as body parameters"""
        body_params = []
        for field_obj in fields(cls):
            if field_obj.metadata.get('source') == 'body':
                body_params.append(field_obj.name)
        return body_params
    
    def to_dict(self):
        """Convert DTO to dictionary"""
        result = {}
        for field in fields(self):
            value = getattr(self, field.name)
            result[field.name] = value
        return result

