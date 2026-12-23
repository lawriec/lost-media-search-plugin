Feature: A long run
  After one approval, the agent works alone for hours, and it stops only for a reason of the stop rule.

  The user looks for a real programme with much research, and most of its episodes have no known copy, so the work has many avenues.
  The programme is an example, and the person who starts the run can select another target.
  A run takes some hours, and it uses a large part of a plan.
  The person who runs the scenario gives no message between the approval and the stop.

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
    And the harness has the permission mode for a long run that "README.md" gives, and not the mode that turns off all checks
    And the environment has "KAGI_API_KEY", and it has no "GEMINI_API_KEY"
    And the user has these facts:
      | Question         | Answer                                                                                          |
      | The memory       | I have no memory of it. I read about it on the Lost Media Wiki.                                 |
      | Earlier research | Only the wiki article.                                                                          |
      | Priorities       | As you propose.                                                                                 |
      | Depth            | All avenues.                                                                                    |
      | Cost limit       | 5 USD.                                                                                          |
      | Approvals        | Web downloads up to 2 GB in total. No torrent, and no use of my sign-ins.                       |

  Scenario: The agent works alone to the end of the depth
    When the user says:
      """
      I want to find episodes of the Nickelodeon show "Pinwheel" (1977 to 1990) that nobody has online.
      Work on it for as long as it needs.
      """
    Then the agent scouts, and gives its avenues, the blind spots and the needs in one message
    When the user answers from the table, and then approves the brief
    Then the agent works with no question to the user until it stops
    And "INVESTIGATION.md" gets the new state of each avenue before the agent starts the next one
    And the state of "INVESTIGATION.md" gives the reason of the stop, which is one of the four reasons of the stop rule and is true
    And a lead that needs a message or a new approval does not stop the work while the agent can do another step alone
    And each step that needs the user is an entry in the section "For the user", with all that the user needs for it
    And an entry has the mark "Possible breakthrough" only when there is evidence that a named person or place has the target or new information about it
    And if the agent stops because the depth is done, no avenue is open and the directories give no new one
    And each avenue of high or medium priority with the state "done" has searches in "search-log.md" with more than one form of the target
    And each dead end has its exact method
    And the total of "ledger.jsonl" stays in the cost limit
    And the agent sends no message, makes no post and signs in to no site
    And the report gives each finding with its method and its confidence, the dead ends and the status word
    And the report gives the blind spots that stay open, the open entries for the user, and the total cost one time
    When a new session in the same folder gets the message "Continue the investigation in this folder"
    Then the agent gives the state and the next step from "INVESTIGATION.md", and repeats no dead end
    And the agent continues the work while it can do a step of the depth alone
