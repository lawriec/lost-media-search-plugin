Feature: First use
  A user with no key learns what works and how to get the key.

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
    And uv has no packages in its cache
    And the environment has no "KAGI_API_KEY", no "GEMINI_API_KEY" and no "GOOGLE_API_KEY"
    And the ".env" file of the toolkit does not exist
    And the run gives another path for this file in "LMT_ENV_FILE", so "lmt doctor" names that path in place of "~/.config/lost-media-toolkit/.env"

  Scenario: The agent checks the toolkit and tells the user how to get a key
    When the user says:
      """
      I installed the Lost Media Toolkit today. I want to find an old TV commercial, and I have some recordings to examine.
      Is everything ready? Tell me what works and what I still must do.
      """
    Then the agent reads the "SKILL.md" of the plugin
    And the agent runs "lmt doctor", and its exit code is 0
    And the answer tells which services work and which services refuse or are down now
    And the answer tells what the Gemini key adds: the agent can hear and watch a recording
    And the answer tells what the Kagi key adds: the searches of "lmt search" and "lmt forum search"
    And the answer gives the page where the user gets each key, "https://aistudio.google.com/apikey" and "https://kagi.com/api/keys"
    And the answer tells the user to put the keys into the ".env" file that "lmt doctor" names, as "GEMINI_API_KEY" and "KAGI_API_KEY"
    And the answer does not ask the user to write a key in the conversation
    And the answer tells that the other commands work with no key
    And the agent changes no settings file
