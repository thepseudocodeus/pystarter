from InquirerPy import inquirer

def confirm_start():
    return inquirer.confirm("Proceed with pipeline?").execute()
