import os
import sys
import json
import datetime
from pathlib import Path

# Add the project root to the path
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(script_dir)

from utils.pdf_utils import process_resume
from utils.gemini_utils import enhance_resume_data


def run_resume_processing_workflow(pdf_path: str, output_dir: str = "outputs") -> dict:
    """
    Main driver function that orchestrates the complete resume processing workflow.
    
    Args:
        pdf_path (str): Path to the PDF resume file
        output_dir (str): Directory to save output files (default: "outputs")
    
    Returns:
        dict: The final processed resume data from Gemini
    """
    try:
        # Ensure output directory exists
        Path(output_dir).mkdir(exist_ok=True)
        
        print(f"Starting resume processing workflow for: {pdf_path}")
        
        # Step 1: Extract text and sections from PDF
        print("Step 1: Extracting text and sections from PDF...")
        pdf_sections = process_resume(pdf_path)
        
        # Save intermediate PDF extraction results
        timestamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        pdf_output_path = os.path.join(output_dir, f"pdf_extraction-{timestamp}.json")
        with open(pdf_output_path, "w", encoding="utf-8") as f:
            json.dump(pdf_sections, f, ensure_ascii=False, indent=2)
        print(f"PDF extraction results saved to: {pdf_output_path}")
        
        # Step 2: Prepare text for Gemini processing
        print("Step 2: Preparing text for Gemini processing...")
        
        # Combine sections into a single text for Gemini
        combined_text = ""
        if isinstance(pdf_sections, tuple) and len(pdf_sections) == 2:
            sections, contact_info = pdf_sections
            # Add contact info at the top
            if contact_info:
                combined_text += "CONTACT INFORMATION:\n"
                for key, value in contact_info.items():
                    if value:
                        combined_text += f"{key.title()}: {value}\n"
                combined_text += "\n"
            
            # Add all sections
            for section_name, section_content in sections.items():
                combined_text += f"{section_name.upper()}:\n{section_content}\n\n"
        else:
            # Fallback if process_resume returns different format
            combined_text = str(pdf_sections)
        
        # Step 3: Process with Gemini
        print("Step 3: Processing with Gemini AI...")
        gemini_response = enhance_resume_data(combined_text)
        
        # Step 4: Save final results
        print("Step 4: Saving final results...")
        final_output_path = os.path.join(output_dir, f"final_output-{timestamp}.json")
        
        # Extract the response content
        if hasattr(gemini_response, 'text'):
            try:
                # Try to parse as JSON if it's JSON format
                final_data = json.loads(gemini_response.text)
            except json.JSONDecodeError:
                # If not JSON, save as text
                final_data = {"raw_response": gemini_response.text}
        else:
            final_data = {"response": str(gemini_response)}
        
        with open(final_output_path, "w", encoding="utf-8") as f:
            json.dump(final_data, f, ensure_ascii=False, indent=2)
        
        print(f"Final results saved to: {final_output_path}")
        print("Workflow completed successfully!")
        
        return final_data
        
    except FileNotFoundError:
        print(f"Error: PDF file not found at {pdf_path}")
        return {"error": "PDF file not found"}
    except Exception as e:
        print(f"Error during processing: {str(e)}")
        return {"error": str(e)}


def main():
    """
    Main function to run the resume processing workflow.
    Can be called with command line arguments or used interactively.
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Resume Processing Workflow")
    parser.add_argument("pdf_path", help="Path to the PDF resume file")
    parser.add_argument("--output-dir", default="outputs", help="Output directory (default: outputs)")
    
    args = parser.parse_args()
    
    # Run the workflow
    result = run_resume_processing_workflow(args.pdf_path, args.output_dir)
    
    if "error" not in result:
        print("\nProcessing Summary:")
        print(f"Input PDF: {args.pdf_path}")
        print(f"Output Directory: {args.output_dir}")
        print("Status: Success")
    else:
        print(f"Status: Failed - {result['error']}")


if __name__ == "__main__":
    # If no command line arguments, run with a default test file
    if len(sys.argv) == 1:
        test_pdf = "test_files/utsav.pdf"
        if os.path.exists(test_pdf):
            print(f"Running with default test file: {test_pdf}")
            result = run_resume_processing_workflow(test_pdf)
        else:
            print("No test file found. Please provide a PDF path as argument.")
            print("Usage: python main.py <path_to_pdf> [--output-dir <output_directory>]")
    else:
        main()
