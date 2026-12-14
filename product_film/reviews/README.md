# Independent blind reviews

Every round, six reviewers are started as separate agents with no shared
context.  Reviewers A–E are **not told how the footage was made**, are not
shown earlier reviews, and are not told what result is hoped for.  Reviewer F
compares the footage with the reference sheet and judges product fidelity only.

| Reviewer | Scope |
|---|---|
| A | 0–10 s |
| B | 10–20 s |
| C | 20–30 s |
| D | material realism (metal, silicone, pearl, stone) |
| E | cinematography, camera movement, lighting |
| F | product fidelity versus the reference sheet |

## Prompt given to reviewers A–E (verbatim, only the file list and scope change)

> You are a veteran commercial product photographer and image-forensics
> specialist. Below are frames taken from a 30-second jewellery product film
> (time stamps are in the file list). I do not know for certain how this film
> was produced and I need your independent professional judgement. Look at
> every listed image with the Read tool before you answer. Be strict and
> specific; do not be polite.
>
> Scope: {scope}
>
> Answer each question, citing the frame(s) you base it on:
> 1. At first glance, does it look like real photography or a CG render?
> 2. Which details, if any, give away artificial production?
> 3. Do the metal reflections obey real optics?
> 4. Does the product appear to float?
> 5. Are shadows and contact relationships natural?
> 6. Do depth of field and focus changes match real lenses?
> 7. Do any materials look plastic?
> 8. Across the consecutive frames supplied, is there flicker, jumping or
>    mechanical-looking motion?
> 9. Give a visual-realism score from 0 to 100.
> 10. Give concrete, actionable changes that would raise the score.
>
> Write your full review to {report_path} and reply with the score and the
> five most important findings.

Reports are stored unedited in `roundN/agent_X.md`; `roundN/summary.md` lists
the scores and what was changed in response.
