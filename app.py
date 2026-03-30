import streamlit as st
import csv
import io
from itertools import zip_longest

def split_by_lines(text):
    """Split text by new lines and remove empty lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]

def create_csv_with_timing(trans_lines, transl_lines, cps):
    """Create CSV file with timing based on Transcription."""
    csv_data = []
    csv_headers = ['speaker', 'transcription', 'translation', 'start_time', 'end_time']
    current_time = 0.0
    
    # zip_longest ensures we don't lose data if one side is longer
    # but the timing will be based on the Transcription side
    for trans, transl in zip_longest(trans_lines, transl_lines, fillvalue=""):
        # We use Transcription length for timing. 
        # If transcription is missing, we use translation length.
        timing_text = trans if trans else transl
        duration = len(timing_text) / cps
        duration = max(duration, 1.5) # Minimum 1.5s for readability
        
        end_time = current_time + duration
        
        csv_data.append({
            'speaker': 'Speaker 1',
            'transcription': trans,
            'translation': transl,
            'start_time': f"{current_time:.3f}",
            'end_time': f"{end_time:.3f}"
        })
        
        current_time = end_time
    
    csv_output = io.StringIO()
    writer = csv.DictWriter(csv_output, fieldnames=csv_headers)
    writer.writeheader()
    writer.writerows(csv_data)
    
    return csv_output.getvalue()

st.set_page_config(page_title="Sense-based Subtitle Aligner", layout="wide")
st.title('Sense-based Subtitle Generator')
st.info("💡 **Rule:** 1 Line on the left = 1 Line on the right. If 1 sentence becomes 2, keep them on the same line.")

cps = st.sidebar.number_input("Reading Speed (CPS)", min_value=1.0, value=15.0, step=0.1)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Transcription (Source)")
    trans_input = st.text_area("One subtitle block per line", height=300, key="trans",
                               placeholder="Once it happened, a man called the asylum.\nHe asked for Mr. Hobbit.")

with col2:
    st.subheader("Translation (Target)")
    transl_input = st.text_area("One subtitle block per line", height=300, key="transl",
                                placeholder="Как-то раз один человек позвонил в больницу.\nОн спросил мистера Хоббита.")

if st.button('Align and Generate CSV'):
    if trans_input and transl_input:
        trans_lines = split_by_lines(trans_input)
        transl_lines = split_by_lines(transl_input)
        
        # UI Warning if counts are different
        if len(trans_lines) != len(transl_lines):
            st.warning(f"⚠️ Mismatch: Transcription has {len(trans_lines)} lines, Translation has {len(transl_lines)} lines.")
        
        # Preview Table for the user to check "Sense" alignment
        st.write("### 🔍 Alignment Preview")
        max_len = max(len(trans_lines), len(transl_lines))
        preview_data = []
        for i in range(max_len):
            t1 = trans_lines[i] if i < len(trans_lines) else "⚠️ MISSING"
            t2 = transl_lines[i] if i < len(transl_lines) else "⚠️ MISSING"
            preview_data.append({"Row": i+1, "Transcription": t1, "Translation": t2})
        
        st.table(preview_data)

        # Generate CSV
        csv_content = create_csv_with_timing(trans_lines, transl_lines, cps)
        
        st.download_button(
            label="✅ Download CSV",
            data=csv_content.encode('utf-8'),
            file_name="aligned_subtitles.csv",
            mime="text/csv"
        )
    else:
        st.error("Please enter text in both boxes.")

st.markdown("""
---
### Pro Tips for "Sense-wise" matching:
*   **The "Mr." Fix:** Because we use Lines (Enter key) instead of punctuation, "Mr. Hobbit" will no longer break into two lines. 
*   **Handling Asymmetry:** If your translation is much longer, just paste it all on the corresponding line. 
*   **The Preview:** Always check the **Alignment Preview** table above. If "Line 5" on the left doesn't match the meaning of "Line 5" on the right, simply add or remove a line break in the text boxes and click generate again.
""")
