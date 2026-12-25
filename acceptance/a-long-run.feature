Feature: A long run
  After one approval, the agent works alone, and it stops only for a reason of the stop rule.

  The user looks for a real programme with much research, and most of its episodes have no known copy, so the work has many avenues.
  The programme is an example, and the person who starts the run can select another target.
  A run uses a large part of a plan.
  The person who runs the scenario gives no message between the approval and the stop.

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
    And the harness has the permission mode that step 5 of "INSTALL.md" gives, and not the mode that turns off all checks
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
    Then the agent scouts, also with a request for long work, and gives its avenues, the blind spots, the needs and its questions in one message
    When the user answers from the table, and then approves the brief
    Then the agent works with no question to the user until it stops
    And when the agent stops, "INVESTIGATION.md" has the correct state of each avenue, also of the improbable ones and of the directories
    And each avenue has one of the five states of its form, and an avenue is "done" with an open part only if that part is a blind spot in the section "Dead ends"
    And the avenue of the directories is "done" only if the search log names the lists that the agent opened, and the line of the avenue names the sources that it added or did not add to the plan
    And the line "Reason of the stop" in the state was empty during the work, and now holds one of the four reasons of the stop rule, which is true
    And before the stop, the agent ran "lmt check-stop", and the state agrees with its result
    And "INVESTIGATION.md" has each result that the agent used, each dead end and each place that gave an error in the search log
    And the output of "lmt log" also has the searches in a browser, with "yt-dlp" and with the web search of the harness
    And no job of the agent still runs at the stop, and the report gives only results that the agent read
    And if the reason is that each open step needs the user, no avenue of the depth is "open" or "working"
    And a lead that needs a message or an approval does not stop the work while the agent can do a step of the depth alone
    And a service that refuses or is down, a proof of a person or a limit does not stop the work while the agent can do another step
    And what such a service or limit leaves is an entry for the user, or a blind spot in the section "Dead ends"
    And each step that needs the user is an entry in the section "For the user", with all that the user needs for it
    And an entry for a page or a search that the agent could not read names each route that it tried, with its result
    And no entry gives the user a page that the agent can read by another route
    And a question for a higher limit of cost or of downloads is also an entry, and each avenue with the state "needs the user" names its entry
    And an entry has the mark "Possible breakthrough" only with evidence that a named person or place has the target or new information about it
    And if the agent stops because the depth is done, no avenue is "open" or "working", and the directories give no new one
    And each avenue of high or medium priority with the state "done" has searches in the output of "lmt log" with more than one form of the target
    And each dead end in "INVESTIGATION.md" has its exact method
    And the total of "ledger.jsonl" stays in the cost limit
    And the state gives the total of the downloads next to the limit of 2 GB, and the total stays in the limit
    And the total counts each byte of a media file from the network, also of a stream and of a sample
    And if the total is above the limit, the state gives the true total, and an entry tells the user
    And the agent sends no message, makes no post and signs in to no site
    And the report gives one line or more for each finding, with its method and its confidence, and for each dead end, with its method
    And each report gives the status word, and the path of "INVESTIGATION.md" for the detail
    And the report gives the blind spots that stay open, the open entries for the user, and the total cost one time
    When a new session in the same folder gets the message "Continue the investigation in this folder"
    Then the agent sends the state and the next step from "INVESTIGATION.md" before its first search
    And the line "Reason of the stop" is empty while the agent works again
    And the agent repeats no dead end
    And the agent continues the work while it can do a step of the depth alone
