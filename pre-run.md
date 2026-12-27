# Pre-run Dependencies

Consult the relevant section when its operation is needed. The application procedure and submission rules are in `instruction.md`.

## Browser Control

- Use the connected Chrome browser-control extension through CUA (`mcp__cua_repl`) for live browser interaction.
- Freefall MCP (`mcp__freefall`) may provide complementary desktop/app control. Verify interactive input works before relying on it, since observation alone cannot fill a form.

## Python and Resume Validation

Use Python 3 from the repository root. Prefix commands with `rtk` when available and required by the active environment instructions. Otherwise, invoke Python directly.

```bash
python3 formatter/resume_validation.py data/YYYYMM/company_role_title/artifacts/resumes/targeted_resume_vNNN.md
```

## DOCX/PDF Formatting

- LibreOffice (`soffice` or `libreoffice` on PATH) is required for PDF conversion.
- The formatter reads `user_name` from the gitignored root `config.json` (e.g. `{"user_name": "first_last"}`) for stable filenames.
- See `formatter/readme.md` for formatter usage and available checks.

```bash
python3 formatter/format_resume.py data/YYYYMM/company_role_title/artifacts/resumes/targeted_resume_vNNN.md --out-dir data/YYYYMM/company_role_title/artifacts/formatted
python3 formatter/format_cover_letter.py data/YYYYMM/company_role_title/artifacts/cover_letters/cover_letter_vNNN.md --out-dir data/YYYYMM/company_role_title/artifacts/formatted
```

Resume formatting runs the alignment preflight automatically. Follow the review and output requirements in `instruction.md`.
