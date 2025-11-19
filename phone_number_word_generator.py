# Phone keypad mapping (from digit to corresponding letters)
keypad = {
    '2': ['A', 'B', 'C'],
    '3': ['D', 'E', 'F'],
    '4': ['G', 'H', 'I'],
    '5': ['J', 'K', 'L'],
    '6': ['M', 'N', 'O'],
    '7': ['P', 'Q', 'R', 'S'],
    '8': ['T', 'U', 'V'],
    '9': ['W', 'X', 'Y', 'Z']
}

# Function to extract words from docx files and store them in a dictionary
from docx import Document
import os

def extract_words_from_docx(docx_path):
    doc = Document(docx_path)
    words = set()
    for para in doc.paragraphs:
        # Assuming each word is in its own line or separated by space
        words.update(para.text.split())
    return words

# Directory where word files are stored
word_dict = {}
directory = 'words_extracted/words/'  # Adjust this path based on where the word files are located

# Extract words from each letter document and store them in word_dict
for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    docx_path = os.path.join(directory, f"{letter}.docx")
    if os.path.exists(docx_path):
        word_dict[letter] = extract_words_from_docx(docx_path)

# Function to map digits to corresponding letters
def get_letters_for_digits(digits):
    letters = []
    for digit in digits:
        if digit in keypad:
            letters.append(keypad[digit])
        else:
            return []  # If digit is 0 or 1, return empty list (no valid mapping)
    return letters

# Function to generate valid word combinations based on phone number segments
def generate_phone_number_words(phone_number):
    digits = str(phone_number)
    if len(digits) != 10:
        return "Invalid phone number. Must be 10 digits."
    
    segments = [digits[:3], digits[3:6], digits[6:]]  # area, exchange, number
    area_letters = get_letters_for_digits(segments[0])
    exchange_letters = get_letters_for_digits(segments[1])
    number_letters = get_letters_for_digits(segments[2])

    if not area_letters or not exchange_letters or not number_letters:
        return f"Invalid phone number {phone_number}, contains 0 or 1"
    
    def backtrack(letters, index, current):
        if index == len(letters):
            return [current]  # If we reach the end of letters, return the current word formed
        result = []
        for letter in letters[index]:
            result.extend(backtrack(letters, index + 1, current + letter))
        return result

    # Generate possible words for each segment
    valid_area_words = backtrack(area_letters, 0, "")
    valid_exchange_words = backtrack(exchange_letters, 0, "")
    valid_number_words = backtrack(number_letters, 0, "")

    valid_combinations = []

    # Check 10-digit representation (area-exchange-number)
    for area in valid_area_words:
        for exchange in valid_exchange_words:
            for number in valid_number_words:
                valid_combinations.append(f"1-{area}-{exchange}-{number}")
    
    # Check 7-digit representation (exchange-number)
    for exchange in valid_exchange_words:
        for number in valid_number_words:
            valid_combinations.append(f"1-{exchange}-{number}")
    
    # Check 3-digit + 4-digit representation (area-number)
    for area in valid_area_words:
        for number in valid_number_words:
            valid_combinations.append(f"1-{area}-{number}")
    
    # Check only exchange
    for exchange in valid_exchange_words:
        valid_combinations.append(f"1-{exchange}")
    
    # Check only number
    for number in valid_number_words:
        valid_combinations.append(f"1-{number}")
    
    # If no valid combinations found, return the number in the default format
    if not valid_combinations:
        valid_combinations.append(f"1-{segments[0]}-{segments[1]}-{segments[2]}")

    # Return valid combinations (or the original number if no valid word-based representation)
    return valid_combinations

# Main function to get user input and generate word-based representations
def main():
    # Step 1: Ask user for phone number input
    phone_number = input("Enter a 10-digit phone number (excluding leading 1): ")
    
    # Step 2: Call function to generate word-based representations
    result = generate_phone_number_words(phone_number)
    
    # Step 3: Print the results
    if isinstance(result, list):
        if result:  # If there are valid results
            print("\n".join(result))  # Print the valid combinations
        else:
            print("No meaningful word-based representation found.")
    else:
        print(result)

# Run the program
if __name__ == "__main__":
    main()
