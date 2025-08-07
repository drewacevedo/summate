<p align="center">
   <img src="summate.png" alt="Summate Logo">
</p>
  
# Summate

A Python tool that generates unified summaries from multiple markdown and text files using Large Language Models (LLMs) through the OpenRouter API. Unlike traditional file-by-file summarization, Summate processes all documents together to analyze relationships, identify shared themes, and provide more cohesive insights.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

## Features

- Batch processing: Summarizes all files in a single API request
- Token count validation (2 million token context limit for gemini-1.5-pro)
- Environment variable configuration with .env file support
- Custom prompt templates from files
- Configurable models and settings
- Error handling for missing or unreadable files
- File type validation (only .md and .txt supported)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/drewacevedo/summate.git
cd summate
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Get an OpenRouter API key from [openrouter.ai](https://openrouter.ai)

4. Create a `.env` file with your configuration:
```bash
cp .env.example .env
```

5. Edit `.env` with your API key:
```
OPENROUTER_API_KEY=your_openrouter_api_key_here
DEFAULT_MODEL=google/gemini-pro-1.5
```

## Usage

### Basic Usage

```bash
python summate.py document.md notes.txt
```

### Using Custom Prompt Template

```bash
python summate.py --prompt-file prompt_example.txt document.md notes.txt
```

### Save Output to File

```bash
python summate.py --output summaries.md document.md notes.txt
```

### Advanced Options

```bash
python summate.py \
  --model "anthropic/claude-3-sonnet" \
  --output summaries.md \
  --prompt-file custom_prompt.txt \
  document.md notes.txt
```

## Command Line Arguments

- `files`: List of markdown (.md) or text (.txt) files to summarize
- `--folder`, `-f`: Folder path to scan for .md and .txt files (alternative to specifying individual files)
- `--model`: Model to use (default from .env or google/gemini-pro-1.5)
- `--output`, `-o`: Output file for unified summary (saves to summaries/ folder if not specified)
- `--prompt-file`, `-p`: File containing custom prompt template (supports {number} placeholder)

**Note:** You must provide either individual `files` or use `--folder` to specify a directory to scan.

## Environment Configuration

Create a `.env` file in the project directory:

```env
# Required: OpenRouter API key
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Optional: Default model to use
DEFAULT_MODEL=google/gemini-pro-1.5
```

## Custom Prompt Templates

The script automatically uses `prompt.txt` as the default prompt if it exists in the current directory or the parameter `--prompt-file` can be used to specify a custom prompt.

You can create custom prompt templates using placeholders:

- `{file_path}`: Path to the file being summarized (for batch processing, this becomes "Multiple files")
- `{content}`: Content of the file(s)

Example prompt file (`custom_prompt.txt`):
```
Analyze the following file and provide a detailed summary:

File: {file_path}

Content:
{content}

Please provide:
1. Main topic or theme
2. Key points or sections
3. Important details or data
4. Overall purpose and context
5. Any actionable items or conclusions

Format your response in a clear, structured manner.
```

**Prompt Priority:**
1. Custom prompt specified with `--prompt-file` argument
2. Default `prompt.txt` file in current directory (if exists)

## Supported File Types

The script only supports:
- Markdown files (.md)
- Text files (.txt)

All other file types will be skipped with a warning message.

## Supported Models

Popular models available on OpenRouter:
- `google/gemini-pro-1.5` (default, balanced performance)
- `anthropic/claude-3-haiku` (fast, cost-effective)
- `anthropic/claude-3-sonnet` (balanced)
- `anthropic/claude-3-opus` (most capable)
- `openai/gpt-4o-mini` (OpenAI's efficient model)
- `openai/gpt-4o` (OpenAI's flagship model)

## Examples

### Basic Usage Examples

#### Summarize specific files
```bash
python summate.py README.md CHANGELOG.md
```

#### Summarize all files in a folder
```bash
python summate.py --folder docs/
```

#### Use custom output filename
```bash
python summate.py --output my_summary.md document1.md document2.txt
```

### Advanced Usage Examples

#### Custom prompt with folder scanning
```bash
python summate.py \
  --folder research_papers/ \
  --prompt-file prompts/academic_summary.txt \
  --output research_summary.md
```

#### Different model with specific files
```bash
python summate.py \
  --model "anthropic/claude-3-sonnet" \
  --output analysis.md \
  report1.md report2.md notes.txt
```

#### Investment analysis example (using included prompt)
```bash
python summate.py \
  --prompt-file prompts/investment_prompt.txt \
  --output investment_analysis.md \
  company_reports/*.md
```

## Output Structure

Generated summaries are saved with the following structure:

```markdown
# Unified File Summary

Generated on: 2024-01-15 14:30:22

Total files processed: 3

--------------------------------------------------------------------------------

[AI-generated summary content here following your prompt template]

--------------------------------------------------------------------------------
```

## Limitations

- **File Size**: Individual files must be under 50KB
- **Total Tokens**: Combined content cannot exceed 2 million tokens
- **File Types**: Only `.md` and `.txt` files are supported
- **API Limits**: Subject to OpenRouter API rate limits and model context windows

## Error Handling

### Common Error Messages

#### Missing API Key
```bash
Error: API key is required. Set OPENROUTER_API_KEY in your .env file
```

#### No Prompt File
```bash
Warning: No prompt file found. Please ensure prompt.txt exists or specify --prompt-file
```

#### File Too Large
```bash
Error: File document.md exceeds maximum size limit of 50KB
```

#### Too Many Tokens
```bash
Estimated total token count: 2500000
Error: Total estimated token count (2500000) exceeds maximum limit of 2 million tokens
```

#### No Valid Files
```bash
No supported files found. Only .md and .txt files are supported.
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
