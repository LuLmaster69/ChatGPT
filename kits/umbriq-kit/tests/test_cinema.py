import json
import unittest
from pathlib import Path
from PIL import Image
from nk.cinema import move, pair
from scripts import cinema, voice
from pipeline import speech


class Cinema(unittest.TestCase):
    def test_pair(self):
        a,b=[Image.new('RGB',(50,50),c) for c in ('red','blue')]
        for dims in ((40,20),(20,40)):
            frames=[pair(a,b,dims,t,accent=None) for t in (0,.325,.65)]
            self.assertEqual([f.getchannel("B").histogram()[255] for f in frames],[0,200,400])
            self.assertEqual(pair(a,b,dims,.325,accent=None).tobytes(),frames[1].tobytes())

    def test_cutout(self):
        for t,xy in [(1,(30,10)),(2,(50,20)),(0,(10,20))]:
            frame=Image.new('RGB',(60,40))
            p=move(frame,Image.new('RGBA',(8,8),'white'),t,(0,2),(4,4),(10,20),(50,20),angles=(0,90),arc=10,shadow=1)
            self.assertEqual(tuple(map(round,p(4,4))),xy)
            self.assertEqual(frame.getpixel(xy),(255,255,255))

    def test_intention(self):
        script='[surge, push] Keep going.\n[reckoning] Come home.'
        v=voice.script_plan(script)
        self.assertLess(v[0][2],v[1][2])
        self.assertIn('push',voice.performance('',v[0][0]))
        self.assertEqual(speech.caption_text(script.splitlines()[0]),'Keep going.')

    def test_board(self):
        plan=json.loads((Path(__file__).resolve().parents[1]/'references/examples/cinema.json').read_text())
        output='\n'.join(cinema.board(plan))
        self.assertIn('00:26',output)
        self.assertIn('tbm=isch',output)
        self.assertNotIn('Choose a cue',output)
        plan['beats'][0].update(scene='',motion='zoom',cue='absent')
        output='\n'.join(cinema.board(plan))
        for word in ['bring the film','camera move','Choose a cue']:
            self.assertIn(word,output)

    def test_open_techniques_and_staging(self):
        plan=json.loads((Path(__file__).resolve().parents[1]/'references/examples/cinema.json').read_text())
        plan['beats']=plan['beats'][:1]
        beat=plan['beats'][0]
        beat['motion']='Volumetric sand and practical silhouettes'
        text='\n'.join(cinema.board(plan))
        for key in ('motion','original','assets','result'):
            self.assertIn(beat[key],text)
        self.assertNotIn('camera move',text)
        beat.update(motion='still',hold_reason='Let the viewer read the decree.')
        self.assertIn('Intentional hold','\n'.join(cinema.board(plan)))

    def test_courier_brief(self):
        from pipeline.art_direction import compile_brief
        path=Path(__file__).resolve().parents[1]/'references/examples/desert-courier.json'
        prompt,brief=compile_brief(path.read_text(encoding='utf8'),[])
        self.assertIn('courier',prompt)
        self.assertNotIn(brief['firstRead'],prompt)
