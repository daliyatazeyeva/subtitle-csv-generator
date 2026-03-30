import streamlit as st
import csv
import io
import re

def split_into_sentences(text):
    """Split text into sentences using punctuation marks."""
    if not text:
        return []
    # Split on punctuation marks while preserving them
    sentences = re.split(r'([.!?。！？])', text)
    
    complete_sentences = []
    for i in range(0, len(sentences)-1, 2):
        sentence = sentences[i].strip()
        punctuation = sentences[i+1]
        if sentence or punctuation:
            complete_sentences.append(sentence + punctuation)
    
    # Catch any trailing text without punctuation
    if len(sentences) % 2 != 0 and sentences[-1].strip():
        complete_sentences.append(sentences[-1].strip())
        
    return [s.strip() for s in complete_sentences if s.strip()]

def create_csv_with_timing(transcription_sentences, translation_sentences, cps):
    """Create CSV file with timing based on transcription character count."""
    csv_data = []
    csv_headers = ['speaker', 'transcription', 'translation', 'start_time', 'end_time']
    current_time = 0.0
    
    # We use the length of the transcription to determine the timing
    # but we iterate through both lists
    for trans, transl in zip(transcription_sentences, translation_sentences):
        # Calculate duration based on transcription character count and CPS
        duration = len(trans) / cps
        # Ensure a minimum duration of 1 second for very short snippets
        duration = max(duration, 1.0)
        
        end_time = current_time + duration
        
        csv_data.append({
            'speaker': 'Speaker 1',
            'transcription': trans,
            'translation': transl,
            'start_time': f"{current_time:.3f}",
            'end_time': f"{end_time:.3f}"
        })
        
        current_time = end_time
    
    # Create CSV content
    csv_output = io.StringIO()
    writer = csv.DictWriter(csv_output, fieldnames=csv_headers)
    writer.writeheader()
    writer.writerows(csv_data)
    
    return csv_output.getvalue()

# Streamlit interface
st.set_page_config(page_title="Subtitle CSV Generator", layout="wide")
st.title('Subtitle CSV Generator')
st.write('Enter your transcription and translation separately. The tool will align them sentence-by-sentence.')

# CPS input
cps = st.number_input(
    "Characters per second (CPS)",
    min_value=1.0,
    max_value=50.0,
    value=15.26,
    step=0.1,
    help="Timing is calculated based on the Transcription length. Default is 15.26"
)

# Two columns for input
col1, col2 = st.columns(2)

with col1:
    transcription_input = st.text_area("1. Paste Transcription (Source Language)", height=300, placeholder="Hello. How are you?")

with col2:
    translation_input = st.text_area("2. Paste Translation (Target Language)", height=300, placeholder="Hola. ¿Cómo estás?")

if st.button('Generate CSV'):
    if transcription_input and translation_input:
        trans_sentences = split_into_sentences(transcription_input)
        transl_sentences = split_into_sentences(translation_input)
        
        # Validation: Check if sentence counts match
        if len(trans_sentences) != len(transl_sentences):
            st.error(f"Mismatch in sentence count! \n\n"
                     f"Transcription has **{len(trans_sentences)}** sentences, "
                     f"but Translation has **{len(transl_sentences)}** sentences. "
                     f"Please ensure every sentence in the source has a matching sentence in the translation.")
            
            # Show comparison to help user find the error
            with st.expander("View sentence alignment debug"):
                max_len = max(len(trans_sentences), len(transl_sentences))
                for i in range(max_len):
                    t1 = trans_sentences[i] if i < len(trans_sentences) else "--- MISSING ---"
                    t2 = transl_sentences[i] if i < len(transl_sentences) else "--- MISSING ---"
                    st.write(f"Line {i+1}: {t1} | {t2}")
        else:
            try:
                # Generate CSV content
                csv_content = create_csv_with_timing(trans_sentences, transl_sentences, cps)
                
                # Display preview
                st.success(f"Successfully aligned {len(trans_sentences)} sentences!")
                st.subheader("Generated CSV Preview")
                st.text_area("CSV Content", csv_content, height=200)
                
                # Download button
                st.download_button(
                    label="Download CSV file",
                    data=csv_content.encode('utf-8'),
                    file_name="aligned_subtitles.csv",
                    mime="text/csv"
                )
                
                # Stats
                total_chars = sum(len(s) for s in trans_sentences)
                total_duration = total_chars / cps
                st.info(f"Total estimated duration: {total_duration:.2f} seconds")
                
            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
    else:
        st.warning("Please provide both transcription and translation text.")

st.markdown("""
---
### How to use:
1. **Transcription:** Enter the text in the original language.
2. **Translation:** Enter the translated text.
3. **Alignment:** Ensure both boxes have the **same number of sentences**. The tool uses punctuation (`.`, `!`, `?`, `。`, `！`, `？`) to split lines.
4. **Timing:** The start and end times are calculated based on the length of the *Transcription* text.
""")