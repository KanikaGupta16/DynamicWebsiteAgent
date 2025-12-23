#!/bin/bash
# Script to test the website analysis API and save results

URL="${1:-https://www.nike.com/}"
OUTPUT_FILE="analysis_results_$(date +%Y%m%d_%H%M%S).json"

echo "Analyzing website: $URL"
echo "Results will be saved to: $OUTPUT_FILE"
echo ""

curl -s "http://localhost:8000/analyze?url=$URL" | python3 -m json.tool > "$OUTPUT_FILE" 2>&1

if [ $? -eq 0 ]; then
    echo "✓ Analysis complete! Results saved to $OUTPUT_FILE"
    echo ""
    echo "Preview:"
    head -50 "$OUTPUT_FILE"
else
    echo "✗ Analysis failed. Check $OUTPUT_FILE for error details."
    cat "$OUTPUT_FILE"
fi

