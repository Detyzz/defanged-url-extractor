# Defanged URL & Link Extractor for Incident Triage

A small command-line tool for IT helpdesk and security teams. It extracts URLs from raw text or email files, defangs them so they cannot be clicked accidentally, and can filter known trusted domains with a local whitelist.

Example:

```text
https://billing.example-malware.com/login
```

becomes:

```text
hxxps[://]billing[.]example-malware[.]com/login
```

## Features

- Extracts `http`, `https`, `ftp`, and `www` links from text.
- Defangs links by changing protocols and replacing dots with `[.]`.
- Removes duplicate URLs while keeping the original discovery order.
- Supports plain text input, piped input, and `.eml` email files.
- Filters trusted domains using a simple local `whitelist.txt` file.
- Uses only Python standard library modules. No external packages required.

## Project Files

```text
defang_url_extractor.py   Main command-line tool
whitelist.txt             Default trusted-domain whitelist
samples/                  Example input files
README.md                 Setup and usage guide
```

## Requirements

- Python 3.10 or newer

Check your Python version:

```bash
python --version
```

On some systems, use:

```bash
python3 --version
```

## Quick Start

1. Clone your GitHub repository:

```bash
git clone https://github.com/Detyzz/defanged-url-extractor.git
cd defanged-url-extractor
```

2. Confirm the files are present:

```bash
ls
```

3. Run the sample:

```bash
python defang_url_extractor.py samples/suspicious-email.txt
```

Expected output:

```text
hxxps[://]billing[.]example-malware[.]com/login?id=12345
hxxp[://]malicious[.]example[.]net/download[.]exe
```

The Microsoft and Google links in the sample are hidden because they are listed in `whitelist.txt`.

## Usage

### Scan a Text File

```bash
python defang_url_extractor.py suspicious-message.txt
```

### Scan an Email File

Use `--email` for `.eml` files:

```bash
python defang_url_extractor.py suspicious-email.eml --email
```

Try the included sample:

```bash
python defang_url_extractor.py samples/suspicious-email.eml --email
```

### Paste or Pipe Text Directly

Windows PowerShell:

```powershell
"Click https://bad.example.com/login now" | python defang_url_extractor.py
```

macOS or Linux:

```bash
echo "Click https://bad.example.com/login now" | python defang_url_extractor.py
```

### Save Results to a File

```bash
python defang_url_extractor.py suspicious-message.txt --output defanged-links.txt
```

### Show Original URLs Beside Defanged URLs

```bash
python defang_url_extractor.py suspicious-message.txt --show-original
```

Output format:

```text
hxxps[://]bad[.]example[.]com/login    (original: https://bad.example.com/login)
```

### Disable Whitelist Filtering

```bash
python defang_url_extractor.py suspicious-message.txt --no-whitelist
```

### Use a Custom Whitelist

```bash
python defang_url_extractor.py suspicious-message.txt --whitelist my-whitelist.txt
```

## Whitelist Format

Add one trusted domain per line:

```text
google.com
microsoft.com
office.com
```

Subdomains are matched automatically. For example, adding:

```text
microsoft.com
```

also filters:

```text
https://login.microsoft.com
https://www.microsoft.com/security
```

Lines beginning with `#` are treated as comments.

## Command Reference

```bash
python defang_url_extractor.py [input] [options]
```

Options:

```text
-e, --email           Parse input as an email message
-w, --whitelist       Path to whitelist file, default: whitelist.txt
--no-whitelist        Do not filter trusted domains
--show-original       Include original URLs in output
-o, --output          Write results to a file
-h, --help            Show help message
```

## Security Notes

- This tool defangs URLs for safer handling and reporting.
- Do not open suspicious links in a normal browser.
- Use a dedicated malware analysis sandbox or approved security tooling for deeper investigation.
- Keep the whitelist small and review it regularly so important suspicious links are not hidden.

## Example Investigation Workflow

1. Save the suspicious email as `.eml` or copy its body into a `.txt` file.
2. Run this tool against the file.
3. Copy the defanged output into the incident ticket.
4. Review untrusted links with your normal security process.
5. Update `whitelist.txt` only for domains your team truly trusts.

## Troubleshooting

### `python` command is not found

Install Python from [python.org](https://www.python.org/downloads/) or use `python3` instead.

### A trusted link still appears

Check that the domain is listed in `whitelist.txt` without `http://`, `https://`, or a path.

Correct:

```text
microsoft.com
```

Incorrect:

```text
https://microsoft.com/security
```

### No URLs are found

Confirm the input contains full links such as:

```text
https://example.com
http://example.com
www.example.com
```

Bare domains like `example.com` are intentionally not extracted by default to reduce false positives.
"# defanged-url-extractor" 
