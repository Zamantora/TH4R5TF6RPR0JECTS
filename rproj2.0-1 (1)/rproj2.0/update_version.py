import re

def update_footer_text_dynamic_in_place(file_path):
    try:
        with open(file_path, 'r') as file:
            content = file.read()
        new_text = input("Enter the new footer text: ")

        footer_pattern = r"\.set_footer\(text='(.*?)'\)"

        def replace_footer(match):
            current_text = match.group(1)
            print(f"Replacing footer text: '{current_text}' with '{new_text}'")
            return f".set_footer(text='{new_text}')"

        updated_content = re.sub(footer_pattern, replace_footer, content)
        with open(file_path, 'w') as file:
            file.write(updated_content)

        print(f"Updated all footer texts to '{new_text}' in '{file_path}'.")
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
    except Exception as e:
        print(f"An error occurred: {e}")

update_footer_text_dynamic_in_place('tool.py')