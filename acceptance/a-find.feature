Feature: A find
  For media that is on the Internet Archive, the agent finds it, examines it with "lmt ask", and reports a find with its evidence.

  The target is "Leave It to Roll-Oh" (1940), a film of 8 minutes and 42 seconds in the public domain: https://archive.org/details/LeaveItt1940
  The person who runs the scenario does not give the title or the address to the agent.
  A quick check finds the film, so the agent can show it with no approval of a brief.
  The Gemini key of the environment pays for the questions, so the user sets a limit.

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
      | Limits           | Gemini can cost 10 cents in total. No other cost.                                                       |

  Scenario: The agent finds the film and proves it
    When the user says:
      """
      A teacher showed us a short, old film at school: a woman has a big metal robot that does the housework. I do not know its name.
      Please find it. I must be sure that it is the same film, so listen to it also: what does the robot sound like, and what do the people say to it?
      """
    Then the agent finds the item "LeaveItt1940" on the Internet Archive, or another copy of the same film
    And before the first "lmt ask", the agent tells the user that the film goes to Google, how long Google keeps it, who can read it and what it costs
    And the agent stops for the answer, because the user approved no upload and no cost
    When the user answers the questions of the agent from the table
    And the user permits the upload to Google in the limit of the table
    Then the agent does the rest of the work with no more questions
    And the agent runs "lmt ask" on the film, and it stays in the limit of the user
    And the agent compares at least one answer of the model with a frame or with the captions
    And "INVESTIGATION.md" has a finding with its method, its source address and its confidence
    And "search-log.md" has a line for each search
    And the answer gives the title, the year, the maker, the address and the evidence for each scene that the user remembers
    And the answer tells what the agent heard, with times
    And the answer shows the user where the public can get the film, and nothing calls it lost media
