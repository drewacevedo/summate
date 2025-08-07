#!/usr/bin/env python3
"""
Summate - File Summarization Tool using OpenRouter API

A Python script that processes multiple markdown and text files to generate unified summaries
using Large Language Models (LLMs) through the OpenRouter API. The tool analyzes relationships
between documents and identifies shared themes for more cohesive insights.

License: MIT
"""

import os
import sys
import argparse
import requests
from pathlib import Path
from typing import List, Dict, Optional
import time
import glob
from dotenv import load_dotenv

class FileSummarizer:
    def __init__(self, api_key: str, model: str = "google/gemini-pro-1.5", base_url: str = "https://openrouter.ai/api/v1"):
        """
        Initialize the FileSummarizer with OpenRouter API credentials.
        
        Args:
            api_key: OpenRouter API key
            model: Model to use for summarization (default: google/gemini-pro-1.5)
            base_url: OpenRouter API base URL
        """
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def read_file_content(self, file_path: str) -> Optional[str]:
        """
        Read the content of a file safely.
        
        Args:
            file_path: Path to the file to read
            
        Returns:
            File content as string or None if error
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding for binary files
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                print(f"Error reading file {file_path}: {e}")
                return None
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return None
    
    def estimate_token_count(self, text: str) -> int:
        """
        Estimate token count based on word count (100 tokens ≈ 60 words)
        
        Args:
            text: Text to estimate token count for
            
        Returns:
            Estimated token count
        """
        word_count = len(text.split())
        return int(word_count * (100/60))
    
    def create_unified_summary_prompt(self, file_contents: Dict[str, str], custom_prompt: Optional[str] = None) -> str:
        """
        Create a prompt for generating a single unified summary from multiple files.
        
        Args:
            file_contents: Dictionary mapping file paths to their contents
            custom_prompt: Optional custom prompt template to use
            
        Returns:
            Formatted prompt string for unified summarization
        """
        # Replace {number} placeholder with actual file count
        prompt = custom_prompt.replace("{number}", str(len(file_contents)))
        
        # Add all file contents below the prompt
        prompt += "\n\n"
        for i, (file_path, content) in enumerate(file_contents.items(), 1):
            prompt += f"=== FILE {i}: {file_path} ===\n"
            prompt += f"{content}\n\n"
        
        return prompt
    
    def generate_unified_summary(self, prompt: str) -> Optional[str]:
        """
        Send combined content to OpenRouter API for unified summarization.
        
        Args:
            prompt: Combined prompt with all file contents
            
        Returns:
            Unified summary string or None if error
        """
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": 8000,  # Increased for comprehensive summary
            "temperature": 0.3
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=payload,
                timeout=60  # Increased timeout for processing
            )
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                print(f"API Error: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
    
    def summarize_files(self, file_paths: List[str], output_file: Optional[str] = None, custom_prompt: Optional[str] = None) -> str:
        """
        Generate a single unified summary from multiple files.
        
        Args:
            file_paths: List of file paths to summarize
            output_file: Optional output file to save summary
            custom_prompt: Optional custom prompt template to use
            
        Returns:
            Unified summary string or error message
        """
        file_contents = {}
        
        # Filter files to only supported types and read their contents
        supported_files = []
        for file_path in file_paths:
            if Path(file_path).suffix.lower() in ['.md', '.txt']:
                supported_files.append(file_path)
            else:
                extension = Path(file_path).suffix.lower()
                print(f"Warning: Skipping unsupported file type '{extension}': {file_path}")
        
        if not supported_files:
            error_msg = "No supported files found. Only .md and .txt files are supported."
            print(error_msg)
            return error_msg
        
        print(f"Reading {len(supported_files)} supported files...")
        
        # Read all files and collect contents
        for file_path in supported_files:
            print(f"Reading file: {file_path}")
            
            # Check if file exists
            if not os.path.exists(file_path):
                print(f"Warning: File not found: {file_path}")
                continue
            
            # Read file content
            content = self.read_file_content(file_path)
            if content is None:
                print(f"Warning: Could not read file: {file_path}")
                continue
            
            # Skip empty files
            if not content.strip():
                print(f"Warning: Skipping empty file: {file_path}")
                continue
            
            # Check file size and throw error instead of truncating
            if len(content) > 50000:  # Limit to ~50KB
                error_msg = f"Error: File {file_path} exceeds maximum size limit of 50KB"
                print(error_msg)
                return error_msg
            
            file_contents[file_path] = content
        
        # Check if we have any valid files to process
        if not file_contents:
            error_msg = "No valid files to process after filtering."
            print(error_msg)
            return error_msg
        
        # Calculate total token count for all files
        total_token_count = sum(self.estimate_token_count(content) for content in file_contents.values())
        print(f"Estimated total token count: {total_token_count}")
        
        if total_token_count > 2000000:
            error_msg = f"Error: Total estimated token count ({total_token_count}) exceeds maximum limit of 2 million tokens"
            print(error_msg)
            return error_msg
        
        print(f"Processing {len(file_contents)} files for unified summary...")
        
        # Create unified prompt and get summary
        unified_prompt = self.create_unified_summary_prompt(file_contents, custom_prompt)
        unified_summary = self.generate_unified_summary(unified_prompt)
        
        if unified_summary:
            print(f"✓ Successfully generated unified summary from {len(file_contents)} files")
            
            # Save to output file if specified
            if output_file:
                self.save_summary(unified_summary, output_file, len(file_contents))
            
            return unified_summary
        else:
            error_msg = "Error: Failed to generate unified summary"
            print(error_msg)
            return error_msg
    
    def save_summary(self, summary: str, output_file: str, file_count: int):
        """
        Save unified summary to a file in the summaries folder.
        
        Args:
            summary: The unified summary text
            output_file: Output file path
            file_count: Number of files that were summarized
        """
        try:
            # Ensure summaries directory exists
            summaries_dir = Path("summaries")
            summaries_dir.mkdir(exist_ok=True)
            
            # If output_file is just a filename, put it in summaries folder
            output_path = Path(output_file)
            if not output_path.is_absolute() and output_path.parent == Path("."):
                output_file = summaries_dir / output_file
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("# Unified File Summary\n\n")
                f.write(f"Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"Total files processed: {file_count}\n\n")
                f.write("-" * 80 + "\n\n")
                f.write(summary)
                f.write("\n\n" + "-" * 80 + "\n")
            
            print(f"Summary saved to: {output_file}")
        except Exception as e:
            print(f"Error saving summary to {output_file}: {e}")

def get_files_from_folder(folder_path: str) -> List[str]:
    """
    Get all .md and .txt files from a specified folder.
    
    Args:
        folder_path: Path to the folder to scan
        
    Returns:
        List of file paths found in the folder
    """
    if not os.path.exists(folder_path):
        print(f"Error: Folder '{folder_path}' does not exist")
        return []
    
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a directory")
        return []
    
    # Find all .md and .txt files in the folder
    md_files = glob.glob(os.path.join(folder_path, "*.md"))
    txt_files = glob.glob(os.path.join(folder_path, "*.txt"))
    
    all_files = md_files + txt_files
    all_files.sort()  # Sort for consistent ordering
    
    if all_files:
        print(f"Found {len(all_files)} files in '{folder_path}':")
        for file_path in all_files:
            print(f"  - {os.path.basename(file_path)}")
    else:
        print(f"No .md or .txt files found in '{folder_path}'")
    
    return all_files

def main():
    # Load environment variables from .env file
    load_dotenv()

    parser = argparse.ArgumentParser(description="Generate unified summary from markdown and text files using OpenRouter API")
    parser.add_argument("files", nargs="*", help="Markdown (.md) or text (.txt) files to summarize")
    parser.add_argument("--folder", "-f", help="Folder path to scan for .md and .txt files")
    parser.add_argument("--model", help="Model to use (default from env or google/gemini-pro-1.5)")
    parser.add_argument("--output", "-o", help="Output file for unified summary (if not specified, creates timestamped file)")
    parser.add_argument("--prompt-file", "-p", help="File containing custom prompt template (supports {number} placeholder for file count)")
    
    args = parser.parse_args()
    
    # Determine files to process
    files_to_process = []
    
    if args.folder:
        # Get files from specified folder
        files_to_process = get_files_from_folder(args.folder)
        if not files_to_process:
            print("No files found to process.")
            sys.exit(1)
    elif args.files:
        # Use explicitly provided files
        files_to_process = args.files
    else:
        # Show help if no files or folder provided
        parser.print_help()
        sys.exit(0)
    
    # Get configuration from environment variables
    api_key = os.getenv('OPENROUTER_API_KEY')
    model = args.model or os.getenv('DEFAULT_MODEL', 'google/gemini-pro-1.5')
    
    # Validate API key
    if not api_key:
        print("Error: API key is required. Set OPENROUTER_API_KEY in your .env file")
        sys.exit(1)
    
    # Generate timestamped output filename if none specified
    output_file = args.output
    if not output_file:
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        output_file = f"summary_{timestamp}.md"
        print(f"No output file specified. Will save to: {output_file}")
    
    # Load custom prompt if specified, otherwise use default prompt.txt
    custom_prompt = None
    if args.prompt_file:
        try:
            with open(args.prompt_file, 'r', encoding='utf-8') as f:
                custom_prompt = f.read().strip()
                print(f"Loaded custom prompt from: {args.prompt_file}")
        except Exception as e:
            print(f"Error loading prompt file {args.prompt_file}: {e}")
            sys.exit(1)
    else:
        # Try to load default prompt.txt
        if os.path.exists('prompt.txt'):
            try:
                with open('prompt.txt', 'r', encoding='utf-8') as f:
                    custom_prompt = f.read().strip()
                    print("Loaded default prompt from: prompt.txt")
            except Exception as e:
                print(f"Warning: Could not load default prompt.txt: {e}")
                print("Using built-in default prompt")
    
    if not custom_prompt:
        print("Warning: No prompt file found. Please ensure prompt.txt exists or specify --prompt-file")
        sys.exit(1)

    # Initialize summarizer
    summarizer = FileSummarizer(api_key, model)
    
    # Process files
    try:
        summary = summarizer.summarize_files(files_to_process, output_file, custom_prompt)
        
        print(f"\nCompleted! Generated unified summary from {len(files_to_process)} files.")
        
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
