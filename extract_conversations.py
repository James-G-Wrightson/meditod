import json

# Read the dialogs file
with open('raw_data/dialogs.json', 'r') as f:
    dialogs = json.load(f)

# Read the annotations file
with open('raw_data/annotations.json', 'r') as f:
    annotations = json.load(f)

# Extract all conversations
conversations = []

for dialog_id, dialog_data in dialogs.items():

    # Create a conversation list with speaker and text
    full_conversation = []
    patient_only = []
    total_words = 0
    first_doctor_removed = False

    # Track counts for abbreviated conversation (first 3 from each speaker)
    doctor_count = 0
    patient_count = 0
    abbreviated_conversation = []

    for utterance in dialog_data['utterances']:
        speaker = utterance['speaker']
        text = utterance['text']

        # Skip the first doctor utterance
        if speaker == 'doctor' and not first_doctor_removed:
            first_doctor_removed = True
            continue

        # Add to full conversation
        full_conversation.append(f"{speaker}: {text}")

        # Add to abbreviated conversation (first 3 from each speaker)
        if speaker == 'doctor' and doctor_count < 3:
            abbreviated_conversation.append(f"{speaker}: {text}")
            doctor_count += 1
        elif speaker == 'patient' and patient_count < 3:
            abbreviated_conversation.append(f"{speaker}: {text}")
            patient_count += 1

        # Count words in the text
        total_words += len(text.split())

        # Add to patient-only conversation if speaker is patient
        if speaker == 'patient':
            patient_only.append(text)

    # Build the conversation dictionary
    conversation_dict = {
        'conversation': full_conversation,
        'abbreviated_conversation': abbreviated_conversation,
        'length': total_words,
        'patient_conversation': patient_only
    }

    # Extract data from annotations
    symptom_values = []
    medical_history_values = []
    medical_test_values = []
    family_history_values = []
    age = 'NA'

    if dialog_id in annotations:
        # Process all utterance annotations for this dialog
        for uttr_annotations in annotations[dialog_id]:
            for ann in uttr_annotations:
                # Extract values from annotations based on slot type
                if 'slot' in ann and 'value' in ann:
                    slot = ann['slot']
                    value = ann['value']

                    # Add to appropriate family (combining all regardless of status)
                    if slot == 'symptom':
                        if value not in symptom_values:
                            symptom_values.append(value)
                    elif slot == 'medical history':
                        if value not in medical_history_values:
                            medical_history_values.append(value)
                    elif slot == 'medical test':
                        if value not in medical_test_values:
                            medical_test_values.append(value)
                    elif slot == 'family history':
                        if value not in family_history_values:
                            family_history_values.append(value)

                # Extract age from basic information slot
                if 'slot' in ann and ann['slot'] == 'basic information':
                    if 'age' in ann:
                        age = ann['age']

    conversation_dict['symptom'] = symptom_values
    conversation_dict['medical_history'] = medical_history_values
    conversation_dict['medical_test'] = medical_test_values
    conversation_dict['family_history'] = family_history_values
    conversation_dict['age'] = age

    conversations.append(conversation_dict)

# Save to a new JSON file
with open('extracted_conversations.json', 'w') as f:
    json.dump(conversations, f, indent=2)

print(f"Extracted {len(conversations)} conversations")
print(f"Saved to extracted_conversations.json")
