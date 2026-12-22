# Quality control

## Numbers

- [ ] `reading_time.py check` exits 0 under the rule named in the brief.
- [ ] Every super holds still for at least its required time, entrance and exit excluded.
- [ ] Captions: no page above 20 characters per second, none under 1 s, none with a gap between 3 frames and half a second.
- [ ] Font size at or above `reading_time.py size` for the frame.
- [ ] Contrast at least 4.5:1, or 3:1 for large text (WCAG 1.4.3 glossary: 18 pt, or 14 pt bold), measured on the worst background frame and on dimmed or upcoming words.
- [ ] All text inside the safe area for the destination.
- [ ] No more than three flashes in any one-second period.

## Frame checks

- [ ] First frame of each entrance: nothing visible before its delay.
- [ ] Settled frame: matches the same text set without splitting (spacing, breaks).
- [ ] Masked reveals: descenders and accents whole.
- [ ] Last frame of each exit: fully gone, no one-frame remnant at the cut.
- [ ] Two renders of the same frame are identical.

## Viewing checks

- [ ] One uninterrupted viewing at the delivery size: everything read once.
- [ ] Watched muted: the message survives.
- [ ] Watched on a phone if it runs on phones.
- [ ] Someone who has not seen the script can repeat the offer and the condition.

## Delivery

- [ ] Copy matches the approved script character for character, including legal text.
- [ ] Fonts licensed for video; tool licences (Remotion) satisfied.
- [ ] Broadcast: flash and pattern test by the broadcaster's tool where required; regulator or clearance body guidance for the market checked. The UK figures here are not the rules of other countries.
