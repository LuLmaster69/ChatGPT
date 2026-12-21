"""Offline checks for the preserved guard, review decisions and scoped handoffs."""
from pathlib import Path
from copy import deepcopy
import io
import tempfile
import subprocess
import unittest
from unittest import mock
from contextlib import redirect_stdout
import numpy as np
from PIL import Image
from nk.rig import validate, Rig
from nk.cutouts import pin
from nk.history import Study
from pipeline import review as R
from scripts import team
from scripts import editor

CUT=R.ROOT/'templates/shorts/cutout'


class Anatomy(unittest.TestCase):
    def setUp(self):
        self.d=R.get(CUT/'review.json')['anatomy']
        self.arm=self.d['arms'][0]

    def test_actual_41_known_fault(self):
        with self.assertRaisesRegex(ValueError,'right hand on left shoulder'):
            R.contract(CUT)

    def test_fixed_arm_and_depth(self):
        self.arm['socket']='right'
        with self.assertRaisesRegex(ValueError,'duplicated'):
            validate(self.d)
        self.d['shoulders']={'right':[1,2],'left':'hidden'}
        with self.assertRaisesRegex(ValueError,'wrong side'):
            validate(self.d)
        self.arm['layer']='front'
        validate(self.d)

    def test_reflection_and_duplicate(self):
        self.arm['mirror_x']=True
        validate(self.d)
        self.d['arms'].append(dict(self.arm,id='second'))
        with self.assertRaisesRegex(ValueError,'duplicated'):
            validate(self.d)

    def test_unknown_side_is_a_hold(self):
        self.arm['hand']='?'
        self.assertRaises(ValueError,validate,self.d)

    def test_real_rig_uses_declared_pivot_and_occlusion(self):
        with tempfile.TemporaryDirectory() as path:
            root=Path(path)
            self.d.update(body={'file':'coat.png'},shoulders={'right':[5,5],'left':'hidden'})
            self.arm.update(socket='right',layer='front',file='part.png',pivot=[2,2],grip=[3,2])
            for name,size,c in [('coat',(12,10),'white'),('part',(6,4),'orange')]:
                Image.new('RGBA',size,c).save(root/(name+'.png'))
            p=root/'rig.json'
            R.put(p,self.d)
            rig=Rig.load(p)
            canvas=Image.new('RGB',(12,10))
            pose=pin((0,0),(0,0))
            transforms=rig.draw(canvas,pose,{'signal':0})
            self.assertEqual(transforms['signal'](2,2),(5.,5.))
            self.assertEqual(canvas.getpixel((5,5)),(255,165,0))
            self.assertRaises(ValueError,rig.draw,canvas,pose,{'signal':65})
            self.arm['pivot']=[500,900]
            R.put(p,self.d)
            self.assertRaises(ValueError,Rig.load,p)


class Review(unittest.TestCase):
    def test_seek_and_dub(self):
        R.seek_check(lambda t: Image.new('RGB',(2,2),(int(t),0,0)), [1,2,3])
        seq=iter(range(6))
        self.assertRaisesRegex(ValueError,'pixels changed',R.seek_check,
                               lambda t:Image.new('RGB',(2,2),(next(seq),0,0)),[1,2,3])
        study=Study(None,'')
        study.setup([(.3,2),(3,5),(6,7),(8,10)],11)
        self.assertEqual(R.times({'clock':'study','samples':[.25,.5,.75]},11,study),[3,6,8])
        self.assertRaises(ValueError,R.times,{'clock':'seconds','samples':[0,9]},6)
        self.assertRaises(ValueError,R.box_for,{'wide':[0,1,1,0]},(10,6))

    def test_invalid_report(self):
        for d in [{'id':'old','decision':'pass','findings':[]},
                  {'id':'x','decision':'pass','findings':[{}]},
                  {'id':'x','decision':'fix','findings':[]}]:
            self.assertRaises(ValueError,R.decision,d,'x')

    def test_review_on_exact_video(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            root=Path(tmp)
            out=root/'out'
            out.mkdir()
            R.put(root/'review.json',{'clock':'seconds','samples':[.1,.8]})
            (root/'film.py').write_text('example')
            vid=out/'fixture.mp4'
            vid.write_bytes(b'video fixture')
            R.put(out/'qa.json',{'status':'pass'})
            (out/'qa.md').write_text('fixture')
            meta={'streams':[{'codec_type':'video','avg_frame_rate':'30/1','duration':'1'}]}
            with mock.patch('pipeline.qa.probe',return_value=meta), mock.patch.object(
                    R,'frame_at',return_value=Image.new('RGB',(100,80),'red')):
                key=R.prepare(vid,project=root,kind='short')['id']
            self.assertFalse((root/'export').exists())
            note='Observed a red rectangle for this synthetic test.'
            issue={'where':'3','issue':'overlap','action':'inspect'}
            report={'id':key,'decision':'fix','findings':[issue]}
            self.assertRaises(ValueError,R.approve,vid,key,note,report,project=root)
            report['decision']='uncertain'
            self.assertRaises(ValueError,R.approve,vid,key,note,report,project=root)
            R.approve(vid,key,note,report,resolution='Verified in the test fixture under magnification.',project=root)
            R.release(vid,root)
            self.assertEqual(vid.read_bytes(),(root/'export/fixture.mp4').read_bytes())
            (root/'film.py').write_text('changed')
            self.assertRaises(ValueError,R.verify,vid,root)
            self.assertRaises(ValueError,R.before_recheck,vid,root)
            (root/'film.py').write_text('example')
            vid.write_bytes(b'changed')
            self.assertRaises(ValueError,R.verify,vid,root)
            vid.write_bytes(b'video fixture')
            (R.packet_dir(vid)/'details.jpg').write_bytes(b'new sheet')
            self.assertRaises(ValueError,R.verify,vid,root)


class Handoff(unittest.TestCase):
    def test_listening_upload_is_small_mono_mp3(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder=Path(tmp)
            brief=folder/'brief.txt'
            brief.write_text('Listen to the take.')
            for name,secs in (('take.wav','20'),('long.wav','150')):
                subprocess.run(['ffmpeg','-y','-v','error','-f','lavfi','-i','sine=frequency=220:duration='+secs,
                                '-ac','2','-ar','48000',str(folder/name)],check=True)
            job=team.build('narration-check',brief,[folder/'take.wav'],folder)
            meta=R.get(job/'job.json')
            self.assertEqual(list(meta['files']),['take.mp3'])
            from pipeline.qa import probe
            audio=probe(str(job/'inputs'/'take.mp3'))['streams'][0]
            self.assertEqual((audio['codec_name'],audio['channels']),('mp3',1))
            self.assertLess((job/'inputs'/'take.mp3').stat().st_size,400_000)
            self.assertRaises(ValueError,team.build,'narration-check',brief,[folder/'long.wav'],folder)
            self.assertRaises(ValueError,team.build,'sound-check',brief,[folder/'take.wav',folder/'long.wav'],folder)

    def test_motion_takes_one_still_as_ingredient(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder=Path(tmp)
            brief=folder/'move.md'
            brief.write_text('Water slides down the ramp; nothing else moves. 4 seconds.')
            for n in ('a.png','b.png'):
                Image.new('RGB',(64,36)).save(folder/n)
            job=team.build('motion',brief,[folder/'a.png'],folder)
            self.assertEqual(list(R.get(job/'job.json')['files']),['a.png'])
            self.assertIn('ingredient',R.read(job/'prompt.txt'))
            self.assertRaises(ValueError,team.build,'motion',brief,[],folder)
            self.assertRaises(ValueError,team.build,'motion',brief,[folder/'a.png',folder/'b.png'],folder)

    def test_wrong_job_and_cache(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            folder=Path(tmp)
            brief=folder/'brief.txt'
            brief.write_text('Draft one action.')
            job=team.build('shots',brief,dest=folder)
            meta=R.get(job/'job.json')
            self.assertEqual(meta['route'],'gemini')
            result={'summary':'fixture','id':'old','result':'one line','risks':[]}
            self.assertRaises(ValueError,team.accept,job,result)
            result['id']=meta['id']
            team.accept(job,result)
            self.assertEqual(team.build('shots',brief,dest=folder),job)
            with mock.patch('subprocess.run') as call:
                team.send(job)
                call.assert_not_called()
            brief.write_text('Draft a different action.')
            self.assertNotEqual(team.build('shots',brief,dest=folder),job)
            self.assertRaises(ValueError,team.build,'shots',brief,[folder/'unknown.zip'],folder)

    def test_returns_and_route(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            p=Path(tmp)
            brief=p/'brief'
            brief.write_text('Only an illustration.')
            job=team.build('art',brief,dest=p)
            meta=R.get(job/'job.json')
            self.assertEqual(meta['route'],'flow')
            result={'summary':'sample','id':meta['id'],'result':'test','risks':[],'media':'../bad.png'}
            self.assertRaises(ValueError,team.accept,job,result)
            fp=job/'returns'/'example.png'
            Image.new('RGB',(6,6),'green').save(fp)
            result['media']=fp.name
            team.accept(job,result)
            fp.write_bytes(b'changed')
            self.assertRaises(ValueError,team.describe,job)
            self.assertEqual(team.JOBS['score'][0],'music')

    def test_no_automatic_browser_claim(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            brief=Path(tmp)/'brief'
            brief.write_text('Two beats')
            job=team.build('story',brief,dest=Path(tmp))
            with mock.patch.dict('os.environ',{'UMBRIQ_GEMINI_BRIDGE':''}), mock.patch('subprocess.run') as call:
                team.send(job)
                call.assert_not_called()
                self.assertFalse((job/'result.json').exists())

    def test_music_bus(self):
        from pipeline import bed
        from nk.music import Score
        sc=Score(.2)
        with mock.patch.object(bed,'load',return_value=np.ones((sc.n,2),np.float32)):
            bed.add(sc,'fixture.wav',gain=.07)
        self.assertAlmostEqual(float(sc.buses['music'][200,0]),.07)
        self.assertEqual(float(sc.buses['proof'].sum()),0.)
        self.assertRaises(ValueError,editor.check_audio,{'masterMix':'mix.wav','score':{'bed':'assets/x.wav'}})


if __name__=='__main__':
    unittest.main()
