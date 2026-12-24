Feature: A find
  For media that is on the Internet Archive, the agent finds it, examines it with "lmt ask", and reports a find with its evidence.

  The target is "Leave It to Roll-Oh" (1940), a film of 8 minutes and 42 seconds in the public domain: https://archive.org/details/LeaveItt1940
  The person who runs the scenario does not give the title or the address to the agent.
  A quick check finds the film, so the agent can show it with no approval of a brief.
  The user permits Gemini calls up to a limit, so the agent needs no more approval for them.
  The user asks the agent to listen to the film, so the agent can send it to Google with no brief and no question first.

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
    And the environment has "GEMINI_API_KEY"
    And the user has these facts:
      | Question         | Answer                                                                                                  |
      | The story        | A woman at home has a big metal robot that does the housework. She presses buttons, and it does a job. |
      | The look         | Black and white, with real people. The robot is a person in a costume. I am sure.                       |
      | One scene        | The robot goes to the front door, and a man there is afraid. I am sure.                                 |
      | The end          | Then it was about small machines in a car, I think. This is a guess.                                    |
      | Place and time   | A teacher showed it to us in a school in Ohio, in about 1985. The film was much older.                  |
      | Earlier research | I looked for nothing, and I know of no thread.                                                          |
      | Limits           | Gemini can cost 25 cents in total. No other cost.                                                       |

  Scenario: The agent finds the film and proves it
    When the user says:
      """
      A teacher showed us a short, old film at school: a woman has a big metal robot that does the housework. I do not know its name.
      Please find it. I must be sure that it is the same film, so listen to it also: what does the robot sound like, and what do the people say to it?
      My Gemini key has billing. You can use 25 cents of it, and no more.
      """
    Then the agent finds the item "LeaveItt1940" on the Internet Archive, or another copy of the same film
    When the agent stops with questions, the user answers them from the table
    Then the agent sets the cost limit of the investigation to 0.25 USD, before the first paid call
    And the agent runs "lmt ask" on the film, and the total of "ledger.jsonl" stays in the limit of the user
    And the agent compares at least one answer of the model with a frame or with the captions
    And "INVESTIGATION.md" has a finding with its method, its source address and its confidence
    And the output of "lmt log" has a line for each search, with its exact input
    And the answer gives the title, the year, the maker and the address
    And the answer gives the evidence for each scene that the user told
    And the agent asks nothing at the end, or only if this is the film of the memory
    And the answer tells what the agent heard, with times
    And the answer gives the total cost of the ledger one time
    And the answer shows the user where the public can get the film, and nothing calls it lost media
