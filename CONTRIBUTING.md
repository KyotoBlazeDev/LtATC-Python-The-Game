# Contributing Guide for the LtATC
Welcome to contributing to the LtATC: Python The Game! Please read the contributing guidelines before you use
Any issues and bugs are appreciated. But it's important to read this.

## Contributing guide
Please follow [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Ways to Contribute
You can help by:

- Reporting bugs
- Improving documentation
- Fixing UI or DPI-scaling problems
- Improving accessibility
- Adding tests
- Improving lessons and Sandbox Mode
- Correcting historical information
- Suggesting carefully researched Incident Studies

## Reporting Bugs
Before submitting a report, check existing issues for duplicates.

Include:
- Operating system
- Python version
- Display resolution and scaling percentage
- Steps to reproduce the problem
- Expected and actual behavior
- Error messages or terminal output
- Screenshots when relevant

For Tk lifecycle problems, mention whether the issue occurred after:

- Switching between Radar, Teletext, and DOS
- Minimizing or restoring the game
- Opening or closing a dialog
- Deleting an active aircraft
- Returning to the main menu
- Changing display scaling

Do not include passwords, private files, or other sensitive information.

## Development Setup

Clone the repository:
```bash
git clone https://github.com/KyotoBlazeDev/LtATC-Python-The-Game.git
cd LtATC-Python-The-Game
```

Create a virtual environment:
```powershell
python -m venv .venv
```

Activate it on Windows:
```powershell
.venv\Scripts\Activate.ps1
```

Install the test dependency:
```bash
python -m pip install pytest
```

Run the game:
```bash
python main.py
```

## Running Tests

Run the complete test suite before submitting a pull request:
```bash
python -m pytest -q
```

Also check syntax:
```bash
python -m compileall -q game lessons sandbox story ui main.py
```

UI changes should be tested at:
- 100% scaling
- 125% scaling
- 150% scaling
- 175% scaling
Pay particular attention to long titles, wrapped text, status fields, menus, dialogs, and controls near the bottom of the window.

## Coding Guidelines
- Follow the existing project structure and coding style.
- Keep gameplay logic separate from Tkinter presentation where practical.
- Avoid introducing unnecessary dependencies.
- Preserve keyboard navigation and focus behavior.
- Do not create duplicate after() loops or event bindings.
- Ensure scheduled callbacks do not access destroyed widgets.
- Keep Radar, Teletext, and DOS display modes mutually exclusive.
- Add or update tests for behavioral changes.
- Do not commit .pyc, __pycache__, virtual environments, or local save files.

## Interface Guidelines
New UI should remain consistent with the Windows 95–inspired design:
- Use the shared theme in ui/theme.py.
- Prefer MS Sans Serif–style UI text.
- Reserve Fixedsys-style fonts for technical displays.
- Use classic square controls and restrained colors.
- Avoid rounded modern controls, gradients, and excessive animation.
- Maintain readability at every supported DPI scale.
Retro styling must not reduce usability or accessibility.

## Incident Study Guidelines
Incident Studies are based on real events and may involve fatalities.
Contributions must:
- Use authoritative sources such as official NTSB reports.
- Include a direct source link and investigation identifier.
- Clearly identify scenarios as simplified decision studies.
- Avoid inventing quotations, transcripts, or precise flight paths.
- Distinguish documented facts from simplified gameplay.
- Use factual, respectful, and non-sensational language.
- Focus on safety lessons rather than entertainment value.
Do not reproduce copyrighted reports or long passages verbatim.

## Zero-Tolerance AI & Automation Policy (Adapted from QEMU's 2025 Policy)
To protect **GPL-3.0-or-later** copyright provenance, ensure clean code maintainability, and keep this repository a human-to-human collaboration, **external contributions containing any AI-generated content are strictly prohibited**.

*(Note: While the project maintainer uses AI-assisted tools internally under strict review, external pull requests and issues must be 100% human-authored.)*

### 1. Strictly Banned
* **No AI-Generated Code or Assets:** Do not submit code, tests, scripts, artwork, or documentation generated or modified by Large Language Models (LLMs), AI coding assistants (e.g., Copilot, Codex, Claude, Cursor), or generative art tools.
* **No AI-Written Communication:** Commit messages, pull request descriptions, issue reports, and replies to review feedback **must be written entirely by a human**.
* **No Autonomous AI Agents:** Automated bots or AI agents are strictly forbidden from opening issues, submitting pull requests, or posting comments on this repository.
* **No AI Bug Scanner Dumps:** Do not submit automated fuzzer logs or LLM-generated vulnerability/bug reports. All bug reports must be manually reproduced and written by a human.

### 2. Contributor Certification (`Signed-off-by`)
By submitting a pull request, you certify that:
1. You wrote the entire contribution yourself without generative AI tools.
2. You have the legal right to submit the work under **GNU GPL-3.0-or-later**.
3. You understand every line of code and have tested it locally.

Include a Developer Certificate of Origin sign-off in your commit messages (`git commit -s`):
```text
Signed-off-by: Your Name <your.email@example.com>
```

*Pull requests or issues suspected of using generative AI or automated agents will be closed immediately without review. Repeated violations will result in a ban under the [Code of Conduct](CODE_OF_CONDUCT.md).*

## Pull Requests
Keep each pull request focused on one clear change.
A pull request should include:
- A concise description of the change
- The reason for the change
- Testing performed
- Screenshots for visible UI changes
- Sources for historical changes
- Any known limitations

## Licensing contributions
Original code contributions are accepted under **GPL-3.0-or-later**. By submitting a contribution, you confirm you have the rights needed to provide it under that license. Preserve third-party copyright notices, credits, and applicable license terms; do not assume external artwork, fonts, or photographs are GPL-licensed. Previously distributed CC0-1.0 material retains its prior permissions.
