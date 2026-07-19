# Python Development Rules

## Code Style (PEP 8)
- Use 4 spaces per indentation level
- Limit all lines to a maximum of 79 characters
- Use blank lines to separate functions and classes
- Use UTF-8 encoding (or ASCII in Python 2)
- Import modules at the top of the file
- Import order: standard library, third-party, local applications
- Avoid extraneous whitespace in brackets and parentheses
- Avoid trailing commas, except for tuples with one element
- Spell correctly: "though", "through", "although"

## Naming Conventions
- Use descriptive names
- Avoid single character names except for counters or iterators
- Use snake_case for functions, variables, and attributes
- Use UPPER_CASE for constants
- Use CamelCase for class names
- Use leading underscore for non-public methods and instance variables
- Use double underscore for class attributes that should not be overridden

## Comments and Docstrings
- Write docstrings for all public modules, functions, classes, and methods
- Follow the docstring conventions (PEP 257)
- Write comments that are complete sentences
- Keep comments up-to-date with code changes
- Avoid obvious comments

## Programming Recommendations
- Avoid comparing boolean values to True or False using ==
- Use isinstance() instead of comparing types directly
- Use 'in' operator to check for membership in collections
- Don't use lambda when a simple function would suffice
- Avoid creating unnecessary objects
- Use list comprehensions instead of map() and filter() when appropriate
- Use string methods instead of the string module where possible
- Use 'is not' instead of 'not ... is' for clarity
- When implementing a class with rich comparison operations, use functools.total_ordering()
- Always use a context manager (the with statement) for resources like files
- Be consistent in return statements (either all return None or all return values)

## Error Handling
- Use try/except blocks for handling exceptions
- Catch specific exceptions whenever possible
- Clean up resources in finally blocks or with context managers
- Don't ignore exceptions without good reason
- When raising exceptions, provide meaningful error messages
- Define custom exception classes when appropriate

## Security
- Validate all input data
- Use parameterized queries to prevent SQL injection
- Be careful with deserializing data from untrusted sources
- Use secure variants of functions (e.g., secrets module for cryptographic operations)
- Keep dependencies updated
- Use virtual environments to isolate dependencies
