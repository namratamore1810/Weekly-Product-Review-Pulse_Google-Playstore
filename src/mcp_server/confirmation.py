def request_confirmation(action_description: str) -> bool:
    """
    Prompts the user in the terminal to confirm an action before it is executed.
    
    Args:
        action_description: A description of the action to be performed.
        
    Returns:
        bool: True if the user confirmed, False otherwise.
    """
    print(f"\n[MCP Action Required] The agent wants to: {action_description}")
    while True:
        response = input("Do you approve this action? (y/n): ").strip().lower()
        if response in ('y', 'yes'):
            print("Action approved.\n")
            return True
        elif response in ('n', 'no'):
            print("Action rejected.\n")
            return False
        else:
            print("Please enter 'y' or 'n'.")
