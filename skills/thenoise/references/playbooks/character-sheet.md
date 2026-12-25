# Character sheet

Goal: one image, several canonical views, identity held tight — the output
becomes the identity reference for every future job featuring this subject
(the identity row of the materials table points back here).

Needs an **edit-trained model**: identity survives an instruction edit
(index-style conditioning), while vision-only models regenerate the subject
and drift. Which edit model to use is user taste — check
`personal/preferences.md` (`editing:` line) first, otherwise ask;
`GET /models` labels (`edit`) narrow the candidates, the user decides.

## Procedure

1. Get the reference image(s) and one sentence about who/what it is.
2. Adapt the template below — it is a sketch, not a quote:
   - **Name the input's medium** ("this photo", "this sketch", "this 3D
     render"): the model treats medium as an invariant unless addressed, so
     say whether the sheet keeps it or converts.
   - **Choose views to suit the subject** — creature vs humanoid vs
     mech/prop; a hooded figure needs back view, a faceless doll does not;
     4–8 views is the useful range.
   - **State the identity invariants as nouns**: face shape, markings,
     colors, accessories, proportions. Generic "keep it identical" is weak.
3. `make_image.py --image REF --prompt "<adapted template>" --count 2`
   (two takes usually beat four).
4. Review every view before delivering: check each invariant you named.
   Retake only the failing views, with that invariant moved earlier in the
   instruction and the failing take's seed printed for contrast.
5. Deliver the sheet, keep the seed + `*.request.json` with it, and note
   the working prompt block in the user's `personal/characters/<name>.md`
   (create it if the user wants the character to persist).

## Template

> Using this <medium> as the exact reference for the character, create a
> character reference sheet: front view, three-quarter view, side view, back
> view, plus <n> facial expressions (<list>), arranged on a plain neutral
> background at consistent scale. Keep strictly identical: <invariants as
> nouns>. <If converting: Render the sheet in <target medium>.>

## Failure patterns

- Identity drifts across views → model not edit-trained enough, or
  invariants were generic; name them concretely.
- Sheet arrives as line art or sketch-style when input was a line drawing →
  the medium clause is missing, not the negative prompt (negation inside
  the prompt backfires; and it is a silent no-op when guidance ≤ 1).
- Views at wildly different scales → re-ask with "consistent scale" earlier
  in the instruction; if persistent, request views one at a time and stitch
  with ffmpeg tile.
