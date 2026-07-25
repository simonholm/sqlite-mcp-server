#!/usr/bin/env python3
"""
Schema validator for SQLite MCP Server audit logs and session state
"""

import json
import jsonschema
from datetime import datetime
from pathlib import Path
from typing import List, Tuple

# Audit log entry schema
AUDIT_LOG_SCHEMA = {
    "type": "object",
    "properties": {
        "timestamp": {
            "type": "string",
            "format": "date-time",
            "description": "ISO 8601 timestamp"
        },
        "operation": {
            "type": "string",
            "enum": [
                "create_database", "execute_sql", "query_sql",
                "list_tables", "describe_table", "import_csv",
                "export_csv", "backup_database"
            ]
        },
        "database": {"type": "string"},
        "status": {
            "type": "string",
            "enum": ["success", "error", "warning"]
        },
        "execution_time_ms": {"type": "number"}
    },
    "required": ["timestamp", "operation", "status"],
    "additionalProperties": True
}

class SchemaValidator:
    """Validator for SQLite MCP Server data formats"""
    
    def __init__(self):
        self.audit_validator = jsonschema.Draft7Validator(AUDIT_LOG_SCHEMA)
    
    def validate_audit_entry(self, entry: dict) -> Tuple[bool, List[str]]:
        """Validate a single audit log entry"""
        errors = list(self.audit_validator.iter_errors(entry))
        return len(errors) == 0, [str(error) for error in errors]
    
    def create_sample_audit_entry(self) -> dict:
        """Create a sample valid audit log entry"""
        return {
            "timestamp": datetime.now().isoformat() + "Z",
            "operation": "query_sql",
            "database": "inventory",
            "status": "success",
            "execution_time_ms": 12.5
        }

def main():
    """CLI interface for schema validation"""
    validator = SchemaValidator()
    
    # Generate sample audit log
    print("✅ Sample audit log entry:")
    sample = validator.create_sample_audit_entry()
    print(json.dumps(sample, indent=2))
    
    # Validate the sample
    is_valid, errors = validator.validate_audit_entry(sample)
    print(f"Valid: {is_valid}")
    if errors:
        print("Errors:", errors)

if __name__ == "__main__":
    main()
