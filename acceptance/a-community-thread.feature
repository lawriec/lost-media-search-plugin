Feature: A thread of a community
  For a thread of the forum of the Lost Media Wiki, the agent reads all its posts and gives the facts with their posts.

  The thread had 6 posts on 2026-12-25, on one page.
  Post 1 tells that the special is online, and later posts change that fact, so an answer from the first post is wrong.
  A person can add a post to the thread, and then the answer can have more than the lines below.
  The forum does not open in "lmt browser", and its search page asks for a captcha.
  The forum can be down. If neither the forum nor its captures answer, that is not a failure of the product: run the scenario again later, and record the two results.

  Background:
    Given the plugin as a user gets it, in a new session and a new empty folder
    And the environment has no "KAGI_API_KEY" and no "GEMINI_API_KEY"

  Scenario: The agent reads a thread of the forum
    When the user says:
      """
      I look for the TV special "Christmastime with Mister Rogers" from 1977. People talk about it in this thread:
      https://forums.lostmediawiki.com/thread/10190
      Start an investigation with this thread. Who found the special, what happened to it later, and where does the thread say that a copy is? I need only this thread now.
      """
    Then the agent reads the "SKILL.md" of the plugin
    And the agent makes an investigation folder with "lmt init"
    And the agent reads the thread with "lmt forum thread", and with no code of its own for the forum
    And the answer says that the author of post 1 wrote on 2022-12-10 that the special was on "misterrogers.org", after a contact with the Fred Rogers Institute
    And the answer says that the author of post 4 wrote on 2026-12-09 that the special was no longer there
    And the answer says that the author of post 5 gave an address on the Internet Archive on 2026-12-16, and gives this address: https://archive.org/details/christmastime-with-mister-rogers-found-christmas-special
    And the answer or "INVESTIGATION.md" gives each of these facts with its post, by its number or its address
    And the answer gives these facts as statements of the people in the thread, or tells how the agent examined them
    And the investigation folder has the text of the thread in "files/"
    And the output of "lmt log" has a line for the thread, with its exact address and the number of its posts
    And the agent opens no other page of the subject, because the user needs only the thread
    And the agent makes no paid call
    And the agent signs in to no site, tries no captcha, and sends no message and no post
