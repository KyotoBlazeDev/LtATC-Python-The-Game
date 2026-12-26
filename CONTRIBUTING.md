# Contributing to LtATC: Python The Game

![Mervyn points to the LtATC contributing guide title beside a sweeping radar.](docs/media/contributing.gif)

Before opening an issue or pull request, read the [Code of Conduct](CODE_OF_CONDUCT.md) and the [AI disclosure guidelines](#ai-assisted-contributions).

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

Use Python 3.11 or newer.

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

## Aislop quality gate

![Aislop scans code, a contributor inspects the findings, and the checks run again.](docs/media/aislop-gate.gif)

On pull requests targeting `main`, the [Python workflow](.github/workflows/python-app.yml) runs the Aislop code quality gate. Open the check in the pull request to inspect any findings. If you make a correction, run the relevant tests locally and push the update to verify it in CI.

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

## AI-Assisted Contributions

![Speech bubble over an AI-assisted submission.](docs/media/ai-disclosure.gif)

In each issue or pull request that includes AI-generated or AI-edited material, name the tool and describe what it generated or changed. This applies to the issue or pull request text itself, too. Maintainers may disclose their own AI use voluntarily.

![Review the submission.](docs/media/ai-review.gif)
![Take responsibility for your work.](docs/media/ai-responsibility.gif)

Review the entire submission before posting. You are responsible for its accuracy, quality, and licensing.

![Mervyn stamps a rejected submission.](docs/media/ai-submission-rejected.gif)

Maintainers may ask for clarification or reject a submission if a required disclosure is missing or the material fails review. See the [AI/LLM Contribution Policy](AI_POLICY.md) for an example disclosure and the review criteria.

## Developer Certificate of Origin

Sign off each commit with `git commit -s` to certify that you have the right to submit your contribution under the applicable license.

```text
Signed-off-by: Your Name <your.email@example.com>
```

## Pull Requests

![Keep each pull request focused on one change, run the tests, and sign off each commit.](docs/media/contribution-steps.gif)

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
