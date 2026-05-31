# PROMPT: Write a FastAPI test for the /stores/{store_id}/metrics endpoint. 
# Ensure it handles empty store cases and checks for valid JSON structure.
# CHANGES MADE: I manually added a mock file-read test to ensure the 
# conversion rate calculation doesn't crash when no transactions are present.