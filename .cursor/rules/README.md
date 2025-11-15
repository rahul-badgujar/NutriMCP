# Cursor Rules for NutriMCP

This directory contains modular Cursor AI rules that guide development practices, code style, and architectural decisions for the NutriMCP project.

## Structure

The rules are organized into separate `.mdc` files, each focusing on a specific aspect of development:

| File | Description | Applies To | Always Active |
|------|-------------|------------|---------------|
| `project-overview.mdc` | Project architecture and core principles | All Python files | ✅ Yes |
| `solid-principles.mdc` | SOLID principles with examples | All Python files | ✅ Yes |
| `coding-practices.mdc` | Clean code standards and style | All Python files | ✅ Yes |
| `testing-tdd.mdc` | TDD workflow and testing requirements | All Python & test files | ✅ Yes |
| `database-migrations.mdc` | Migration best practices | Migration files | ⏸️ Contextual |
| `python-specific.mdc` | Python-specific guidelines | Python files | ⏸️ Contextual |
| `mcp-tools.mdc` | MCP tool creation guidelines | mcp_server.py | ⏸️ Contextual |

## How It Works

### Automatic Application

Rules with `alwaysApply: true` are always included in Cursor's context. These are the core principles that should guide all development.

### Contextual Application

Rules with `alwaysApply: false` are applied only when working with files matching their `globs` pattern. This keeps the context focused and relevant.

### Glob Patterns

Each rule specifies which files it applies to using glob patterns:

- `**/*.py` - All Python files
- `migrations/**/*.sql` - SQL migration files
- `mcp_server.py` - Specific file

## Rule Format

Each `.mdc` file follows this structure:

```mdc
---
description: Brief explanation of the rule's purpose
globs: ["pattern1", "pattern2"]
alwaysApply: true/false
---

# Rule Title

Rule content in Markdown format with examples, best practices, and guidelines.
```

## Benefits of This Structure

### 1. Modularity
- Each rule is independent and focused
- Easy to update specific areas without affecting others
- Clear separation of concerns

### 2. Scoped Context
- Rules apply only to relevant files
- Reduces cognitive load on AI
- Improves suggestion quality

### 3. Version Control
- All rules are tracked in Git
- Changes are auditable
- Team members share same standards

### 4. Discoverability
- Easy to find specific guidelines
- Clear organization by topic
- Searchable content

## Modifying Rules

### Adding a New Rule

1. Create new `.mdc` file in this directory
2. Add frontmatter with description, globs, and alwaysApply
3. Write rule content in Markdown
4. Update this README with the new rule

Example:
```mdc
---
description: Guidelines for API error handling
globs: ["mcp_server.py", "database.py"]
alwaysApply: false
---

# API Error Handling

Guidelines and patterns for consistent error handling...
```

### Updating an Existing Rule

1. Edit the `.mdc` file directly
2. Maintain backward compatibility when possible
3. Update examples to reflect current best practices
4. Commit changes with descriptive message

### Disabling a Rule

Set `alwaysApply: false` and use very specific globs, or remove the file entirely.

## Rule Hierarchy

1. **Always Active** (`alwaysApply: true`)
   - Core principles that apply everywhere
   - Project overview and architecture
   - SOLID principles
   - Clean coding practices
   - TDD requirements

2. **Contextual** (`alwaysApply: false`)
   - Specific to certain file types or modules
   - Migration guidelines
   - MCP tool patterns
   - Python-specific details

## Usage in Development

### When Writing Code

Cursor will automatically:
- Apply relevant rules based on file type
- Suggest code following the patterns
- Validate against principles
- Provide examples from rules

### When Reviewing Code

Use rules as checklist:
- Does code follow SOLID principles?
- Are tests written (TDD)?
- Is documentation complete?
- Are naming conventions followed?

### When Refactoring

Rules guide improvements:
- Breaking functions into smaller units
- Improving naming
- Adding type hints
- Enhancing documentation

## Related Documentation

- [DEVELOPMENT.md](../../DEVELOPMENT.md) - Complete development guide
- [tests/README.md](../../tests/README.md) - Testing guide
- [migrations/README.md](../../migrations/README.md) - Migration guide
- [CURSOR_RULES_SUMMARY.md](../../CURSOR_RULES_SUMMARY.md) - Implementation overview

## Maintenance

These rules should be:
- ✅ Kept up to date with project evolution
- ✅ Referenced in code reviews
- ✅ Updated when patterns change
- ✅ Used as onboarding material
- ✅ Treated as living documentation

## Questions?

If you're unsure about a rule or practice:
1. Check the relevant `.mdc` file for examples
2. Review [DEVELOPMENT.md](../../DEVELOPMENT.md) for detailed explanations
3. Look at existing code for patterns
4. Ask in code review

