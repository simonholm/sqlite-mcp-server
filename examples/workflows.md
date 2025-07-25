# Example Workflows for SQLite MCP Server

This document provides practical examples of how to use the SQLite MCP server in combination with the filesystem MCP for powerful data workflows.

## Basic Database Operations

### 1. Creating a Database
```
Create a new database called "inventory" for managing product data.
```

### 2. Setting Up Tables
```
In the inventory database, create a products table with columns: id (primary key), name, category, price, quantity, and created_date.
```

### 3. Adding Data
```
Insert some sample products into the inventory database: 
- Laptop ($999.99, Electronics, qty: 10)
- Office Chair ($299.00, Furniture, qty: 5)
- Coffee Mug ($12.50, Office, qty: 25)
```

## File + Database Integration

### 4. CSV Import Workflow
```
Check if there's a products.csv file in my workspace. If it exists, import it into a new table called "imported_products" in the inventory database.
```

### 5. Data Export Workflow
```
Query the inventory database for all electronics products, then export the results to a CSV file called "electronics_report.csv".
```

### 6. Backup and Documentation
```
Create a backup of the inventory database, then generate a markdown report showing all tables and their row counts, and save it as "database_summary.md".
```

## Advanced Data Analysis

### 7. Sales Analysis Pipeline
```
1. Create a sales database with tables for transactions, customers, and products
2. Import sales data from "monthly_sales.csv" 
3. Run queries to find:
   - Top 5 best-selling products
   - Total revenue by category
   - Customer purchase patterns
4. Export each analysis to separate CSV files
5. Create a comprehensive sales report as a markdown document
```

### 8. Inventory Management Workflow
```
1. Check current inventory levels in the database
2. Identify products with quantity < 10 (low stock)
3. Export low stock items to "reorder_list.csv"
4. Update inventory quantities based on new shipment data from "new_shipments.csv"
5. Generate an updated inventory report
```

### 9. Multi-Database Analysis
```
1. Create separate databases for "sales" and "inventory"
2. Import relevant CSV files into each database
3. Query both databases to analyze:
   - Which products sell fastest vs. inventory levels
   - Revenue per category vs. storage costs
4. Export combined analysis to "business_insights.csv"
5. Create executive summary document
```

## Data Transformation Examples

### 10. Data Cleaning Pipeline
```
1. Import raw data from "messy_data.csv" into a staging table
2. Clean the data using SQL:
   - Remove duplicates
   - Standardize category names
   - Fix price formatting
3. Insert cleaned data into the main products table
4. Export the cleaned dataset for review
```

### 11. Reporting Automation
```
Create an automated monthly report that:
1. Queries sales data for the current month
2. Calculates key metrics (total sales, average order value, top products)
3. Exports detailed data to "monthly_details.csv"
4. Generates a formatted markdown report with charts and insights
5. Creates a backup of all data before archiving
```

### 12. Data Migration Workflow
```
1. Export all data from an existing database to CSV files
2. Create a new optimized database structure
3. Import and transform the data into the new schema
4. Validate data integrity by comparing record counts
5. Generate migration report documenting the process
```

## Integration Patterns

### Pattern 1: File → Database → Analysis
```
CSV File → Import to Database → SQL Analysis → Export Results → Generate Report
```

### Pattern 2: Database → Backup → Documentation
```
Query Database → Export Backup → Create Schema Documentation → Archive Files
```

### Pattern 3: Multi-Source Aggregation
```
Multiple CSV Files → Import to Separate Tables → JOIN Queries → Unified Export → Summary Report
```

## Practical Use Cases

### Small Business Inventory
- Track products, suppliers, and stock levels
- Generate reorder reports when inventory is low
- Analyze sales trends and popular products

### Project Management
- Store project data, tasks, and timelines
- Track team member assignments and progress
- Generate status reports and resource allocation summaries

### Financial Tracking
- Import bank statements and categorize transactions
- Track expenses by category and time period
- Generate budget reports and spending analysis

### Research Data Management
- Store experimental data and results
- Query datasets for statistical analysis
- Export subsets for further processing in other tools

## Tips for Effective Usage

1. **Plan Your Schema**: Design your database tables before importing data
2. **Use Descriptive Names**: Make table and column names clear and consistent
3. **Regular Backups**: Create database backups before major changes
4. **Document Your Workflow**: Keep notes on your data processing steps
5. **Validate Results**: Always check exported data for accuracy
6. **Leverage Both MCPs**: Use filesystem MCP for file management and SQLite MCP for data operations

These examples demonstrate the power of combining file operations with database capabilities for comprehensive data workflows.
