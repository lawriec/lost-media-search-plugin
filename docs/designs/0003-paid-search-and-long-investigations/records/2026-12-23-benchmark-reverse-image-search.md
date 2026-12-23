# 2026-12-23: benchmark of Google Cloud Vision for reverse image search

The report of a benchmark for PRD 0003, from the design session.
The text is word for word, apart from the format and three paths of a temporary folder.
The test images are frames and pictures of media of other people, so they are not in the repo.
[PRD 0003](../prd.md) holds the decisions that are in force.

## The reverse image benchmark: result

Date of the run: 2026-12-23.

### The question

Does Google Cloud Vision Web Detection find something that an agent does not find with its eyes and a text search?

### The run

- **Images:** 16 images with a known answer, and one crop of each image.
  Images 15 and 16 are the controls, so 14 images count.
- **Vision:** 64 calls (each image and each crop, with `maxResults` 10 and 50) and 1 test call.
  Each call had status 200.
  The median time was 0.57 s.
  The cost was 0 USD, because 65 units are in the 1,000 free units of a month.
  The list price is 0.23 USD.
- **Text baseline:** an agent that did not know the answers.
  It used its eyes and the built-in web search of Claude Code, with at most 6 searches for each image.
  It used no image search, and it did not identify a person from the face.
- **Marks:** A is a match (a page or a matching image shows the same item).
  B is an identity (an entity or a title gives the correct title).
  A false lead is a wrong best guess or a wrong title in the first 3 pages.
  A generic label is a miss.

### The result for each image

| # | Image | Text baseline | Vision, full image | Vision, crop |
| --- | --- | --- | --- | --- |
| 1 | YouTube thumbnail of a found commercial (Xevious, 1983) | Identified | **A**: the thumbnail of the correct video is a full match | Miss |
| 2 | Frame from the middle of the same video | Not identified | Miss | Miss |
| 3 | Image 2, cropped to the person | Not identified | Miss | Miss |
| 4 | Image 2 at low quality | Not identified | Miss | Miss |
| 5 | Frame of a VHS recording (The New Shock Theater, 1999) | Identified (the show, not the episode) | Miss | Miss |
| 6 | Picture from an article (MaxiVision infomercial) | Not identified | Miss | Miss |
| 7 | Title card (La Loca Luz Caraballo, 1975) | Identified, from the text in the image | Miss | Miss |
| 8 | Station bumper (Manhattan Cable TV, 1984) | Not identified | **A**: the thumbnail of the correct YouTube video is a full match | Miss |
| 9 | Logo with no name (Swan Video, 1982) | Identified, from a text description of the logo | **False lead**: best guess "longship" | False lead |
| 10 | VHS cover (Diamond, Baba Sala) | Identified, from the text in the image | Miss | Miss |
| 11 | Image 10 as a photograph | Identified, from the text in the image | Miss | Miss |
| 12 | Frame of a Japanese drama (1992) | Not identified | Miss | Miss |
| 13 | Frame of a cartoon (Wanadi, 1981) | Not identified | Miss | Miss |
| 14 | Press photo (Sons and Daughters, 1974) | Not identified | **A**: 4 full matches of the file on Wikimedia Commons | Miss |
| 15 | Positive control (Jaws) | Identified, from memory | B: the entity "Jaws", but also "Dirty Harry" | Miss |
| 16 | Negative control (a new drawing) | Not identified, which is correct | No match, which is correct | No match |

### The counts for the 14 images

| Measure | Text baseline | Vision |
| --- | --- | --- |
| Solved | 6 | 3 |
| False leads | 0 | 1 |
| Solved by this route only | 5 (images 5, 7, 9, 10, 11) | 2 (images 8, 14) |
| Solved by the two routes together | 8 | 8 |

- **New hits of Vision: 2** (images 8 and 14).
- The rule from before the test: build an image command if Vision gives 3 or more new hits, with at most 3 false leads.
  With 1 or 2 new hits: write only a recipe in the skill, or do nothing.
- **Result by the rule: no image command.**

### What the answers show

- **Vision finds a picture only when the same picture is on the web as a picture.**
  The 3 matches are two YouTube thumbnails and one file of Wikimedia Commons.
- **A frame from the middle of a video is not found**, also when the video is on YouTube: 0 of 4 frames (images 2, 5, 12 and 13).
  Images 3 and 4 are changed copies of image 2, and Vision missed them too.
- **A crop finds nothing:** 0 of 16 crops, also for the 3 images that the full picture finds.
- **Vision does not read text.**
  It missed the title card and the cover, which name their titles.
- **Most pages in the answer are noise.**
  41 of 61 pages in `pagesWithMatchingImages` have no matching image.
  They come from the best guess label ("performance", "hand", "sitting"), and they stand before the correct pages (first correct page at rank 6 to 9).
- **For image 8, the correct item is only in `fullMatchingImages`**, as the address of a YouTube thumbnail.
  No page names it.
- **The entity list changes between two calls for the same image.**
  For the Jaws frame, one call gives "Clint Eastwood" and "Dirty Harry" first, and the other call gives "Steven Spielberg" and "Jaws" first.
  For image 1, the entity "Xevious" is first in one call and not in the list of the other call.
- `maxResults` 50 gives some more pages than 10 (14 against 10 for image 1).
  The matching images are the same in 31 of 32 pairs.

### The group of visually similar images

The rule of the test did not count this group.
After the test, I looked at it for each of the 11 missed images.
Vision gives 20 similar pictures for a call.
Each one is only the address of a picture, with no page and no title.
I downloaded 167 of the 220 pictures (53 downloads failed) and compared each one with the test image by eye.

- **The group holds pictures of the same kind, not the same item.**
  The cartoon frame got frames of other cartoons.
  The title card got other black-and-white title cards.
  The drama frame got frames of other dramas, each with a woman with a similar haircut.
  The cover got other painted covers.
- **One exception: image 2.**
  The first similar picture is the same shot of the same commercial.
  It comes from the article that reports the find, and its address has the title: `images.timeextension.com/…/xevious.1280x.jpg`.
  It is first in each of the 4 calls for image 2.
  It is not there for image 3 (a closer crop) and image 4 (low quality).
- **When an agent compares the similar pictures by eye, Vision solves image 2 also.**
  Then the new hits are 3 (images 2, 8 and 14), and the two routes together solve 9 of 14.
  This is a change of the rule after the test, and one image makes the difference.
- **A crop to a face gets faces of other persons** from social media (image 3).
  Such a picture must never become an identification of a person.

### Does Vision bring other pictures of the same work?

No picture in an answer has a score.
A full match, a partial match and a similar picture are each only an address, and the order is the only rank.
Only the entities have a score.

Seven more calls answered the question (calls 66 to 72, so 72 units in all).
Each call sent another picture of the same work: a YouTube thumbnail of the work, or the complete source picture.

| Test image | The other picture | Does Vision know the other picture? | Did the test image bring it? |
| --- | --- | --- | --- |
| 2 (Xevious, helmet shot) | The thumbnail of the same video, another shot | Yes (the full match of image 1) | No |
| 12 (Japanese drama) | Thumbnail `Xu8_8w4WYmY`, another shot | Yes, and Vision names the drama and two actors | No |
| 12 (Japanese drama) | Thumbnail `kQTcRFGEQB0`, another shot | Yes, and Vision names the drama | No |
| 6 (MaxiVision) | Thumbnail `r9iu6DWrjSw`, the title shot | Yes (4 full matches) | No |
| 7 (La Loca Luz Caraballo) | Thumbnail `3Sw2nV8JZHA`, another shot | Yes, with the page of a Fandom wiki about the found film | No |
| 13 (Wanadi) | Thumbnail `CdKKBiOalUo` | No | No test |
| 5 (Dr. Creep) | Thumbnail `hNzDEDpWr5A`, another episode | No | No test |
| 6 (MaxiVision) | The complete article picture (image 6 has 28% cut off) | Yes (the article is the full match) | No |

- **Another shot of the same work did not come: 0 of 5 pictures in 4 works.**
  Vision has each of these pictures, and the test frame brought none of them, in no group.
- **The Jaws frame got no similar picture from the film: 0 of 19**, and the web has very many pictures of this film.
  Its partial matches are the same shot: I could download 2 of the 4, and the two show the same shot.
  The partial match of image 1 is also the same shot.
  The partial match of the logo (image 9) is a picture of a fan, so it is false.
- **A cut picture can lose its match.**
  Vision finds the complete article picture of image 6, and it does not find the same picture with the top 28% cut off.
- **So Vision matches a shot, and not a work.**
  The similar group follows the look of the picture: the persons, their places and the colours.
- **A match can come with a wrong entity.**
  For the thumbnail of La Loca Luz Caraballo, the correct wiki page is a match, and the first entity is "Issa Rae" (score 8.59).
- **The use that follows:** send many frames of one clip.
  When one frame is a picture that is on the web, Vision names the work.
  This test sent one frame for each work, so it does not measure that use.

### The limits

- 14 images are few: one more hit changes the result of the rule.
- The baseline used the built-in web search, not the paid search API.
  A better search can only make the baseline stronger.
- Images 5, 8, 10 and 13 became public between October and December 2026, so an index can be behind.
- Google Lens, Yandex and TinEye by hand are not in this test.
- One person gave the marks.
  The 3 matches are confirmed by the video identifier or the file name.
- The baseline used 7 searches for image 9, one more than its limit.
  The answer came from search 5.

### Files

- The images, the answers, the raw Vision answers, the baseline and the scripts of the run were in a temporary folder.
