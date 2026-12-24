Feature: A dead page
  For a page that is gone, the agent gets the text from a web archive and records the search.

  The page was on GeoCities, which closed in 2009, and its address now opens the home page of Yahoo.
  The Wayback Machine has captures of the page, for example 20001007170107, and oocities.org has a second copy.
  An archive can be down. If no archive answers, that is not a failure of the product: run the scenario again later, and record the two results.

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder

  Scenario: The agent reads the page in an archive
    When the user says:
      """
      I look for home recordings of the American soap opera "Sunset Beach". A fan had a page about her tapes, but the page is gone:
      http://www.geocities.com/TelevisionCity/Stage/1217/Multimedia/Tape_Trade.html
      Start an investigation with this page. Which episodes did the fan have, and on which kinds of tape? I need only this page now.
      """
    Then the agent reads the "SKILL.md" of the plugin
    And the agent gets the page with "lmt archive", or from another web archive
    And the answer says that the fan had each episode after June 29, 1998, apart from the days with no broadcast
    And the answer says that the episodes were on video tape and on audio tape
    And the answer names the archive of the copy, and gives its address, and its date when the archive gives one
    And the answer or "INVESTIGATION.md" gives these facts as a statement of the fan, and not as a proof that the tapes exist now
    And the investigation folder has the copy of the page in "files/"
    And the output of "lmt log" has a line for each command that searched or got a page, with the exact address and the result
    And the agent sends no message to the fan
