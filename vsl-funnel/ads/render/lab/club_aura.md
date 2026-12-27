# club_aura: the great room behind the walnut panels

The panels of `club_room.py` no longer open on a shelf 1.4 m behind him but on a library two storeys high, 8.5 m deep, with a gallery that comes back towards the lens, a window from sill to ceiling and a town in five distances of haze. He sits in a buttoned leather chair. One file, `club_aura.py`; `club_room.py`, `study.py` and the film stay as they are and are only called.

```
. env.sh pro_impossible                                   # needs $LF/tmp/club (club_room.py) ; own layers in $LF/tmp/aura (35 MB)
python3 club_aura.py paint                                # the town: 4 s
for l in "hall_strip .75 64" "hall_soft .75 64" "hall_lamp .4 48" "hall_depth .5 4" "chair_lamp 1.5 64" "chair_key 1.5 64" "chair_soft 1.5 64" "desk_lamp 1.2 64" "desk_key 1.2 64" "fchair_lamp .4 80" "lamp_on 1.4 120" "lamp_soft 1.4 100"; do THR=2 nice -n 10 $BPY club_aura.py blend $l; done
python3 club_aura.py test OUT.png 90 228 440 550          # the film's own frames with this room (OUT=2: 4K); nothing of the film is changed
```

## How the editor calls it (r_pro5_impossible.frame, two lines)
```python
import club_aura as A
a_, b_ = shot(n)[1:3]; move = camera(max(a_, n - .25)), camera(min(b_ - .01, n + .25))      # never across a cut
R  = A.room(st, c, n, tw, move, expose(n))                    # in place of Y.room(st, c, tw)
P_ = Y.stage(R, ...)                                          # as it is
P_ = A.front(P_, st, c, n, c['te'], expose(n), move, A.things(n))      # after stage, before tone, grade, captions
```
- **In**: `st` = the room state of the film, every key means what it meant (`strip` the light in both storeys, `city`, `win`, `lamp`, `soft`, `X`, `off`, `red` ...). New, all optional: `chair=0` takes his chair away, `chair_at=(right, down)` moves it in the picture (the shot of the forty windows has its own place, else it would hide two of them), `air=0` the beam and the dust. `c` = the camera of the shot; `c['face']` tells the chair where he sits (without it there is no chair). `tw` = tower of forty windows, as before: it stands between the town and the glass.
- **Out**: `room` = one linear picture of everything behind him. `front` = the same picture with what lies before him. `move` gives each plane its own motion blur: at the fastest point of 205-228 the library runs about 35 px a frame, without blur it would strobe. `move=None` = none.
- `A.things(n)` says what may stand in front: the closed file 68-134, 182-278, 733-754; the visitor's chair 205-278, it leaves the picture by itself. Nothing under words, nothing beside the shop.
- Parts for own use: `room(..., parts={})` fills `parts['hall']` (town + library, before the panels); `far(picture, zmap(), cam)` moves any picture with a depth map to where the camera stands.

## The planes, from the lens to the horizon
| metres | what | blur, px | why it is there |
|---|---|---|---|
| .72 | shoulder of the visitor's chair, only 205-222 | 25 | the camera passes something: the space begins before the desk |
| 1.16 | closed file, tape, edge of its paper | 6 | the desk is used; first step into depth on the right |
| 1.60 | he | 0 | |
| 1.86 | his chair: oxblood leather, deep buttons, row of dull steel nails | 3 | he sits instead of being pasted; calm dark ground round neck and shoulders |
| 2.30 | lamp, its beam, dust | 6.5 | as before, drawn finer |
| 2.60 | walnut panels | 1.5 | as before |
| 7.75 / 4-7.75 | gallery with rail; its left arm runs towards us | 6 | tells the height, and the one line that runs into depth |
| 8.50 | two storeys of books, uprights, sash bars, curtain (seen when the camera has travelled) | 6 | the size of the room |
| 500 and more | near towers, two middle ones, a mast with a red light (4.3 s a breath), three skylines, cloud bank | 8-9 | the night is a place |

The library is one picture with a depth for every pixel (`hall_depth`): each pixel looks up the point the camera's way has brought to it, so the gallery really turns against the wall. It is rendered sharp and thrown out of focus afterwards with a round disc; true blur at f/2.1 would be 17 px and leave no books.

## Tried and left out
Standing drops on the glass (read as stars, then as snow), one running drop and breath on the panes (invisible at 8 m), a cut tumbler near the lens (a brown blob with a bar of light), an inkwell on the file (a pepper mill in front of his arm), coffers (only 50 px of ceiling would show: walls that leave the picture say more), a reflection of the lamp in the window (it would fall on the wall beside it: it could only be faked).
