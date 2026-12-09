# Requirements that apply only in some slices

`spec-task` Section 4 sends you here when a slice matches one of the cases below. Apply every rule whose case matches.

## Where a change shows up

1. If a requirement or story says where a change will show up, such as which environments get it, list every environment the repository deploys and, for each, quote the line in the file or script that deploys it showing the change reaches it. If the change cannot reach an environment, give that environment its own requirement or put it in Section 5's out-of-scope list.

## The same edit in many places

1. If the slice will make the same edit in three or more places, such as one marker on every field or one check in every handler, name the shared place that will carry it, such as a component, a helper, or a base class, and make building that place its own task ahead of the edits. Name that place in the story the operator approves.

## A step left to the operator

1. If a story leaves a step to the operator, check whether a tool on this machine could do it, such as the gh CLI or a cloud CLI. If one can, give the step to the agent instead, and have the story name the remote write the operator approves at the stop.

## Comparing against reference material

1. Give a requirement to compare against reference material a proof that fails when no reference is saved: name a directory outside the repository for the reference images, and make the proof list at least one image there beside the capture. Require the card's note to name each reference image used; a search result with no picture is not a reference.

## Behavior the product's screens never request

1. Where the slice's behavior is reachable only by a request the product's own screens never send, such as a server refusing a save no edit can produce, say so in the slice's last requirement, the one whose proof a person can look at and operate. Prove it with the test that sends the request, have the demo show the screens behaving as before, and never forge the request at the demo.

## A person operates the thing

1. Where the definition of released says a person operates the thing, prove one requirement by the input that person sends, the press, keystroke, or request itself arriving as it does in the assembled product, never by calling the code it would reach. If `project-drive` is listed, load it for how to send real input; if not, say so in one line and write the requirement anyway.
2. Have the card carrying that requirement write the operator's steps and commit no script: its design writes the demo file's operate-it steps into `/.tmp/demos/<date>-<slug>/demo.md` by `demo-task` Section 3's method, with a "check after" line for each thing the person will see, and its check reads "walked at the demo". Add no browser test, drive script, or driver to the repository.
3. Aim that input at the thing as a person sees it, never at a coordinate the code returns: name the target from the screen, and compare what answers the input against what the person aims at.
