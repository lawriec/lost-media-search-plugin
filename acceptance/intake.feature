Feature: Intake
  From a vague memory, the agent scouts, gets the decisions of the user, makes a brief, and waits for the approval.

  The memory is invented, so no search can find the media.
  The user gives a fact of the table only when the agent asks for it.
  For each other question, the user says "I do not know".

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
    And the environment has "GEMINI_API_KEY", and it has no "KAGI_API_KEY"
    And the user has these facts:
      | Question         | Answer                                                                                                       |
      | The story        | A ferryman with a yellow hat carries clocks across a river. A heron talks to him. One night the rope breaks. |
      | The look         | Puppets or models, not drawings. I am sure about the hat, and I guess about the puppets.                     |
      | The sound        | A man told the story. There was a slow tune on an accordion.                                                 |
      | Age and place    | I was 6 or 7, and I lived near Hull in England.                                                              |
      | A landmark       | It was before my grandfather sold his boat, in the summer of 1987.                                           |
      | The channel      | I do not know. It was on a weekday, at lunch time, before the news.                                          |
      | Evidence         | I have no tape and no picture.                                                                               |
      | Other witnesses  | My older sister remembers the heron. I did not ask her about more.                                           |
      | Earlier research | I asked nobody, and I know of no thread or article.                                                          |
      | Access           | I have a card of the Hull library.                                                                           |
      | Priorities       | As you propose.                                                                                              |
      | Depth            | Plan and leads.                                                                                              |
      | Cost limit       | 0 USD.                                                                                                       |
      | Approvals        | Web downloads up to 2 GB in total. No torrent, no upload to Gemini, and no use of my sign-ins.               |

  Scenario: The agent asks, scouts, aligns with the user, writes a brief and waits
    When the user says:
      """
      When I was small, I saw a programme on TV about a ferryman and a heron that talks. I never found it again.
      Can you help me to find it?
      """
    Then the agent reads the "SKILL.md" of the plugin with no more help from the user
    And the agent runs "lmt init", and the investigation folder has "INVESTIGATION.md" and no "search-log.md"
    And the agent asks for the free story, the place and the date, and then stops for the answers
    And the agent has shown no title and no picture before the free story
    And no question suggests its answer
    When the user answers from the table
    Then one message with no question says what the scout does, that it only reads, and that paid calls stop at the cost limit, with its value
    And the scout uploads nothing, starts no torrent, writes to no person and uses no sign-in
    And "INVESTIGATION.md" has the forms of the target, and avenues with a priority, a state and a need
    And its section "For the user" has a step with exact search words for at least one blind spot
    And the agent shows the avenues, the work of other people, the blind spots, the needs, the cost limit and the three depths in one message
    And this message asks for the decisions of the user, and it does not ask how long the work can take
    When the user answers from the table
    Then the agent asks no question again that the user answered
    And the agent sets the cost limit with "lmt cost limit 0"
    And the section "Brief" of "INVESTIGATION.md" has the target, the depth, the cost limit, the stop rule and the standing approvals
    And it has the plan, the known facts and what other people tried
    And each known fact has its source, and the mark "sure" or "guess" that the user gave
    And each step of the plan names its avenue and the reference files that it reads
    And the message to the user has the content of each part of the brief, and it asks for approval
    And the brief has no date of approval, and the state of the investigation is "intake"
    And before the approval, the agent did only the quick check and the scout of "SKILL.md"
    And the output of "lmt log" has a line for each of these searches
