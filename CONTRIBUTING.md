# Contributing to Economic Research Lab

Thank you for your interest in contributing to Economic Research Lab (ERL).

ERL is an open-source project focused on economic data acquisition, statistical analysis and interactive exploration of datasets, initially using the Eurostat data ecosystem.

Contributions are welcome, including bug reports, documentation improvements, code contributions, testing and feature suggestions.

## 1. Before Contributing

Before starting work, please:

- Check the existing [issues](https://github.com/Rodrigo-Tripa/Economic/issues) to avoid duplicating work.
- For significant changes, open an issue first to discuss the proposed implementation.
- Keep contributions focused and consistent with the project's current architecture.
- Avoid introducing unnecessary dependencies.

For major architectural changes, discuss the proposal before implementation.

## 2. Development Environment

### Requirements

- Python 3.12 or newer
- Git
- pip

### Clone the Repository

```bash
git clone https://github.com/Rodrigo-Tripa/Economic.git
cd Economic
````

### **Install Dependencies**

Install the project with development and web dependencies:

```bash
python -m pip install -e ".[dev,web]"
```

## **3. Development Workflow**

Create a dedicated branch for your changes:

```bash
git checkout -b feature/your-feature
```

Use descriptive branch names:

- `feature/` — new functionality
- `fix/` — bug fixes
- `docs/` — documentation changes
- `refactor/` — internal improvements
- `test/` — test-related changes

Keep changes focused. Avoid mixing unrelated features, refactoring and bug fixes in the same pull request.

## **4. Code Quality**

ERL uses automated tools to maintain code quality and consistency.

Before submitting a contribution, run:

### **Tests**

```bash
pytest
```

### **Linting**

```bash
ruff check .
```

### **Static Type Checking**

```bash
mypy src
```

All checks should pass before submitting a pull request.

New functionality should include appropriate tests. Bug fixes should include regression tests whenever practical.

## **5. Coding Guidelines**

Contributions should follow these principles:

- Maintain consistency with the existing project structure.
- Prefer readable, maintainable and explicitly typed Python code.
- Use clear and descriptive names.
- Handle external API failures and invalid data explicitly.
- Avoid unnecessary complexity and premature abstraction.
- Keep responsibilities separated between data acquisition, processing, storage, statistics and API layers.
- Document public interfaces and non-obvious implementation decisions.
- Avoid committing generated files, temporary data, virtual environments or local configuration.

Do not introduce breaking changes without documenting their impact.

## **6. Working with Economic Data**

Data-related contributions should prioritize correctness, reproducibility and traceability.

When working with external datasets:

- Preserve relevant metadata and dimension information.
- Handle missing observations and invalid values explicitly.
- Avoid silently changing original data.
- Respect the structure and semantics of the source dataset.
- Document transformations and assumptions.
- Keep API communication and data processing responsibilities separated.

Contributions involving Eurostat should follow the official API and dataset specifications.

## **7. Documentation**

Documentation is part of the project, not an optional addition.

When introducing or modifying functionality:

- Update the README when project-level information changes.
- Document new API endpoints and parameters.
- Explain relevant configuration changes.
- Include examples where they improve usability.
- Keep documentation consistent with the actual implementation.

Do not document planned functionality as if it were already implemented.

## **8. Commit Messages**

Use concise and descriptive commit messages.

Recommended prefixes:

| Prefix      | Purpose                       |
| ----------- | ----------------------------- |
| `feat:`     | New functionality             |
| `fix:`      | Bug fix                       |
| `docs:`     | Documentation                 |
| `refactor:` | Code restructuring            |
| `test:`     | Tests                         |
| `perf:`     | Performance improvements      |
| `build:`    | Build system and dependencies |
| `ci:`       | Continuous integration        |

Examples:

```plaintext
feat: add dataset metadata endpoint
fix: handle missing Eurostat observations
docs: update installation instructions
test: add JSON-stat transformation tests
refactor: improve dataset storage layer
```

## **9. Pull Requests**

When your changes are ready:

1. Run the test suite and quality checks.
2. Review your changes for unrelated modifications.
3. Commit your work with a descriptive message.
4. Push your branch to GitHub.
5. Open a pull request against `main`.

A pull request should include:

- A clear description of the changes.
- The problem being addressed.
- The implementation approach.
- Relevant test results.
- Screenshots for user-interface changes, where applicable.
- Any known limitations or breaking changes.

Keep pull requests focused and reasonably small.

## **10. Reporting Bugs**

When reporting a bug, include:

- A clear description of the problem.
- Steps to reproduce it.
- Expected behavior.
- Actual behavior.
- Relevant error messages or logs.
- Python version and operating system.
- Relevant dataset or API information, when applicable.

Avoid including credentials, private information or sensitive data in issue reports.

## **11. Feature Suggestions**

Feature suggestions should describe:

- The problem or limitation.
- The proposed functionality.
- Its expected value to economic research or data analysis.
- Possible implementation considerations.

Major features should be discussed before substantial implementation work begins.

## **12. License**

By contributing to Economic Research Lab, you agree that your contributions will be licensed under the project's Apache License 2.0.

Contributions must be your own work or appropriately licensed material that you have permission to submit.

Thank you for helping improve Economic Research Lab!!
