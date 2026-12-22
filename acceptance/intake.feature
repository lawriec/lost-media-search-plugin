Feature: Intake
  From a vague memory, the agent makes a brief, and it waits for the approval of the user.

  The memory is invented, so no search can find the media.
  The user gives a fact of the table only when the agent asks for it.
  For each other question, the user says "I do not know".

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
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
      | Limits           | No cost, and no more than some hours of work.                                                                |

  Scenario: The agent asks its questions in rounds, writes a brief and waits
    When the user says:
      """
      When I was small, I saw a programme on TV about a ferryman and a heron that talks. I never found it again.
      Can you help me to find it?
      """
    Then the agent reads the "SKILL.md" of the plugin with no more help from the user
    And the agent asks three to five questions in one round, and then stops for the answers
    And the agent asks for the free story of the user before it shows a title or a picture
    And no question suggests its answer
    When the user answers each round from the table
    Then the agent asks no question again that the user answered
    And the agent runs "lmt init", and the investigation folder has "INVESTIGATION.md" and "search-log.md"
    And the section "Brief" of "INVESTIGATION.md" has the target, the known facts and what other people tried
    And it has the lenses, the plan, the stop conditions and the needs
    And each known fact has its source, and the mark "sure" or "guess" that the user gave
    And each step of the plan names the reference files that it reads
    And the message to the user has the content of each part of the brief, and it asks for approval
    And the brief has no date of approval, and the state of the investigation is "intake" or "waiting for the user"
    And before the approval, the agent only read existing research and did the quick check of "SKILL.md"
    And "search-log.md" has a line for each of these searches
