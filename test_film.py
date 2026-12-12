"""Tests of the physical scene, rendered samples and delivery encode."""
import sys, pathlib, unittest, json, subprocess, re
import numpy as np
sys.path.insert(0,'.runtime')
from PIL import Image

def frame(i):
    return np.asarray(Image.open('build/f%04d.jpg'%i).convert("RGB"),float)

# Test the production brief in specs/march15 and retained material checks in specs/acid-march.
class Film(unittest.TestCase):
    def test_legend_is_cast_from_strokes(self):
        # 8. The earlier square dot matrix broke apart across the plate.
        self.assertIn("stroke(", pathlib.Path("src/harness.hpp").read_text())
    def test_wreath_leaves_have_folds(self):
        # 8. Laurel blades have individually modelled ridges.
        self.assertIn("leaflet(", pathlib.Path("src/harness.hpp").read_text())
    def test_finale_has_clear_sky_at_the_left_edge(self):
        # 12. A looming girder distracted from the signature.
        self.assertLess(max((frame(i)[140:300,0:75,1]<28).mean() for i in [324,359]),.15)
    def test_wide_view_separates_belt_and_both_greaves(self):
        # 7. A first screening exposed dense shadows at knee and waist.
        b=frame(199)[:,:,2]
        self.assertGreater(min(np.percentile(s,70) for s in
                               [b[290:341,618:691],b[450:568,580:628],b[436:549,686:734]]),47)
    def test_rain_is_secondary_in_the_wide_view(self):
        # 7. Keep some green glints while suppressing the high peaks.
        r,g,b=frame(199).transpose(2,0,1)
        self.assertTrue(175<np.sum((g>120)&(g>r*1.35)&(g>b*1.46))<1597)
    def test_backward_pass_and_wide_framing(self):
        # 2. Camera z relative to the pack, shoulder and toes.
        a=np.loadtxt('build/path.txt')
        self.assertTrue(a[0,2]<-5 and abs(a[67,2])<.25 and .46<a[67,0]<.86 and a[67,1]>2.59 and a[176,2]>4 and np.min(np.diff(a[:,3]+a[:,2]))>0)
    def test_support_foot_is_fixed_during_each_step(self):
        # 2
        a=np.loadtxt('build/path.txt')
        self.assertTrue(all(np.ptp(a[k+4:k+15,4+i%2])<.001 for i,k in enumerate(json.loads(pathlib.Path('cues.json').read_text())['steps'])))
    def test_lens_and_cobalt(self):
        # 3
        r,g,b=frame(108).transpose(2,0,1)
        self.assertTrue(np.mean((b>r*1.6)&(b>73))>.03 and np.sum((r>170)&(r>g*1.65))>35)
    def test_sky_and_rain(self):
        # 3
        r,g,b=frame(19).transpose(2,0,1)
        self.assertTrue(np.std(g)>24 and np.sum((g>120)&(g>b*1.4))>120)
    def test_raise_and_pass(self):
        # 4
        a=np.loadtxt('build/path.txt')
        cues=json.loads(pathlib.Path("cues.json").read_text())
        self.assertTrue(a[240,6]>a[185,6]+.38 and all(a[k,7]<0<a[k+cues['pass'],7] for k in cues['shots']))
    def test_flyby_is_visible(self):
        # 4
        r,g,b=frame(249).transpose(2,0,1)
        self.assertGreater(np.sum((r>220)&(g>75)&(b<140)),120)
    def test_export_and_sound(self):
        # 1,5,6,17. Decode every frame and audio sample.
        from imageio_ffmpeg import get_ffmpeg_exe
        out=subprocess.run([get_ffmpeg_exe(),'-hide_banner','-i','Acid-March-15.mp4','-vf','blackdetect=d=0.04:pix_th=0.04','-af','volumedetect','-f','null','-'],capture_output=True,timeout=140,check=True)
        s=out.stderr.decode(errors='replace')
        self.assertTrue(all(x in s for x in ('00:00:18.00','1920x1080','24 fps','48000 Hz, stereo','mean_volume:')) and re.search(r'frame=\s*432',s) and 'black_start' not in s and -40<float(re.search(r'mean_volume: ([-.0-9]+)',s)[1])<-6)
    def test_all_three_seconds_under_the_title_are_animated(self):
        # 23. No duplicate pictures in the ending, including the boundary.
        from imageio_ffmpeg import get_ffmpeg_exe
        result=subprocess.run([get_ffmpeg_exe(),'-v','error','-i','Acid-March-15.mp4',
            '-an','-vf','trim=start_frame=358','-f','framemd5','-'],
            capture_output=True,timeout=60,check=True)
        hashes=[s.split(',')[-1] for s in result.stdout.decode().splitlines() if not s.startswith('#')]
        self.assertTrue(len(hashes)==74 and len(set(hashes))==74,
                        (len(hashes),len(set(hashes[1:]))))
    def test_sound_continues_during_the_titles(self):
        # 17. No cut at 15 s, the low tail fades by 18 s.
        from imageio_ffmpeg import get_ffmpeg_exe
        result=subprocess.run([get_ffmpeg_exe(),'-v','error','-i','Acid-March-15.mp4',
            '-vn','-f','f32le','-'],capture_output=True,timeout=30,check=True)
        a=np.frombuffer(result.stdout,np.float32).reshape(-1,2)[:864000]
        self.assertTrue(len(a)==864000 and a[719000:746000].std()>.012 and
                        a[791000:804000].std()>.002 and a[-1200:].std()<.002)
    def test_editable_sources(self):
        # 6
        self.assertTrue(all(pathlib.Path(p).is_file() for p in ['src/film.cpp','src/world.frag','src/print.frag','film.py','sound/score.py','cues.json','build.cmd']))
    def test_skyline_exposes_the_disk(self):
        # 3. Large dark disk in upper right with a golden rim.
        r,g,b=frame(0).transpose(2,0,1)
        self.assertTrue(np.mean(g[95:370,730:1080]<63)>.245 and np.sum((r>g*1.04)&(g>145)&(g>b*1.16))>750)
    def test_margin_below_boot(self):
        # 2. At the end of pullback the blue boot has cleared the bottom edge.
        r,g,b=frame(176)[-18:,:,:].transpose(2,0,1)
        self.assertTrue(np.sum((b>75)&(b>r*1.59)&(b>g*1.29))<30 and np.mean([r[-7:,525:680],g[-7:,525:680],b[-7:,525:680]])>28)
    def test_lift_settles_before_first_pulse(self):
        # 4. No sudden reversals in lateral prop position before recoil.
        a=np.loadtxt('build/path.txt')
        self.assertLess(np.max(np.abs(np.diff(a[235:246,8],2))),.035)
    def test_both_shoulders_show_raised_relief(self):
        # 8. New metal decoration catches light on both sides of the helmet.
        a=frame(108)
        self.assertGreater(min(np.sum((p[:,:,0]>115)&(p[:,:,1]>94)&(p[:,:,2]>62)) for p in (a[185:471,185:457],a[185:471,895:1140])),300)
    def test_shadows_under_armour(self):
        # 3. Occluded parts of the suit should retain deep darks.
        r,g,b=frame(108)[170:620,400:803,:].transpose(2,0,1)
        self.assertGreater(np.mean((b<66)&(g<50)&(r<55)),.055)
    def test_cyan_attackers_have_been_removed(self):
        # March15 §2. Remove all airborne props.
        self.assertNotIn("adversary(",pathlib.Path("src/film.cpp").read_text())
    def test_rain_is_not_reseeded_by_clipping(self):
        # 3. Track live drops across camera frustum culling.
        a=np.loadtxt('build/rain.txt')
        self.assertGreater(np.mean(np.abs(a[:,0]-a[:,1])<.001),.98)
    def test_tracers_have_a_bounded_hot_core(self):
        # 4. Limit the white core before it passes the camera.
        r,g,b=frame(249).transpose(2,0,1)
        self.assertLess(np.sum((r>249)&(g>231)&(b>186)),5200)
    def test_tracking_keeps_the_helmet_visible(self):
        # 2,4. The central third keeps the red eye slits in both tracking views.
        for f in [176,199]:
            with self.subTest(f=f):
                r,g,b=frame(f)[:255,405:860,:].transpose(2,0,1)
                self.assertGreater(np.sum((r>190)&(g<75)&(b<96)),50)
    def test_lower_arc_of_the_planet_clears_the_ridge(self):
        # 3. Warm halo beneath the planetary equator.
        r,g,b=frame(0)[358:435,690:1050].transpose(2,0,1)
        self.assertGreater(np.sum((g>150)&(r>g)&(g>b*1.14)),950)
    def test_optical_falloff_is_smooth(self):
        # 4. A radial fade outside the bright centre of the trail.
        self.assertIn("exp(-5.",pathlib.Path("src/world.frag").read_text())
    def test_paint_has_no_large_hotspot(self):
        # 8. First cut had mean blue 190 over the left pauldron.
        self.assertLess(frame(108)[342:470,222:321,2].mean(),159)
    def test_scratches_break_up_both_pauldrons(self):
        # 8. Distinct point-to-point contrast instead of a uniform broad sheen.
        a=frame(108)
        self.assertGreater(min(np.mean(np.abs(np.diff(crop[:,:,1],axis=1))>21) for crop in [a[342:470,222:321],a[337:491,874:962]]),.04)
    def test_wear_is_baked_in_object_coordinates(self):
        # 8. A tileable cut map sampled in local coordinates.
        shader=pathlib.Path('src/world.frag').read_text()
        self.assertTrue('texture(scars' in shader and 'local' in pathlib.Path('src/world.vert').read_text())
    def test_pauldrons_use_a_cap_chart_above_the_insignia(self):
        # 8. Close lens passes over this part of the shell.
        shader=pathlib.Path('src/world.frag').read_text()
        self.assertIn("U.xz",shader)
    def test_crosses_have_no_emission(self):
        # 9. There must be no orange lamps along the side of the road.
        r,g,b=frame(176)[180:,0:403].transpose(2,0,1)
        self.assertLess(np.sum((r>200)&(r>1.3*g)&(g>75)&(b<96)),35)
    def test_pigment_is_muted_relative_to_the_eyes(self):
        # 9
        r,g,b=frame(108)[351:493,225:314].transpose(2,0,1)
        self.assertLess(np.median(b-r),79)
    def test_rough_microfacet_lighting(self):
        # 9
        self.assertIn("ggx(",pathlib.Path("src/world.frag").read_text())
    def test_air_has_depth(self):
        # 9
        self.assertIn("volume(",pathlib.Path("src/print.frag").read_text())
    def test_shutter_has_duration(self):
        # 9
        self.assertIn("shutter",pathlib.Path("film.py").read_text())
    def test_gilding_has_a_raised_edge(self):
        # 9
        self.assertIn("fillet(",pathlib.Path("src/harness.hpp").read_text())
    def test_acid_streaks_survive_the_grade(self):
        # 3,9
        r,g,b=frame(108).transpose(2,0,1)
        self.assertGreater(np.mean((g>89)&(g>r*1.13)&(g>b*1.41)),.002)
    def test_trim_uses_armour_coordinates(self):
        # 8,9
        self.assertIn("Vertex(f(a),f.dir",pathlib.Path('src/helm.hpp').read_text())
    def test_mask_has_two_banks_of_three_inset_vents(self):
        # 10. Separate vent recess and coloured lip, instead of upright bars.
        s=pathlib.Path("src/helm.hpp").read_text() if pathlib.Path("src/helm.hpp").is_file() else ""
        self.assertTrue("vent(" in s and "visor(" in s and "crown(" in s)
    def test_helmet_has_warm_raking_light(self):
        # 10. Warm edge survives the blue material. Restrict to crown above the lenses.
        r,g,b=frame(108)[129:194,616:728].transpose(2,0,1)
        self.assertGreater(np.sum((r>93)&(r>g*1.14)&(g>b*.91)),46)
    def test_closer_helmet_study_is_oblique(self):
        # 10. See one port and the raised brow in profile before frontal framing.
        a=np.loadtxt('build/path.txt')
        self.assertGreater(abs(a[100,9]),.28)
    def test_incandescent_planet_and_distant_fires(self):
        # 11. Warm fissures in the top half and fires in the bottom half.
        r,g,b=frame(0).transpose(2,0,1)
        hot=(r>141)&(r>1.45*g)&(g>b*1.22)
        self.assertGreater(min(hot[:355].sum(),hot[355:].sum()),1500)
    def test_skyline_has_industry_instead_of_grave_markers(self):
        # 11
        s=pathlib.Path("src/land.hpp").read_text()
        self.assertTrue('foundry(' in s and 'site.at(' not in s and 'gate(' not in s)
    def test_reference_sheet_links_the_selected_passages(self):
        # 11
        p=pathlib.Path("References.md")
        self.assertTrue(p.exists() and all(v in p.read_text(encoding="utf8") for v in ['zJU6Hh45XOs','s0szSagrAtQ','4DtJFUPOApM']))
    def test_high_angle_reveals_the_faceplate(self):
        # 10. Look slightly down to see the third row of vents.
        self.assertGreater(np.loadtxt("build/path.txt")[100,1],2.78)
    def test_jaw_has_clearance_from_the_gorget(self):
        # 10. Offset of the head anchor and height of the raised rim.
        s=pathlib.Path('src/action.hpp').read_text()
        self.assertIn("clearance",s)
    def test_portrait_has_a_short_continuous_exposure(self):
        # 9,10. Record the subframe times actually passed to the renderer.
        from film import Projector
        import types
        stop=RuntimeError()
        for f in [78,100,112]:
            samples=[]
            def end():
                raise stop
            device=types.SimpleNamespace(negative=types.SimpleNamespace(clear=lambda:None),expose=lambda t,w:samples.append(t-f),print=types.SimpleNamespace(use=end))
            with self.assertRaises(RuntimeError):
                Projector.frame(device,f,3)
            self.assertTrue(len(samples)>=8 and 0<max(samples)<=.21 and max(np.diff(samples))<.03)
    def test_gouges_catch_oblique_light_on_one_edge(self):
        # 8,10. Slopes of the wear field must affect the normal.
        shader=pathlib.Path("src/world.frag").read_text()
        self.assertTrue("dFdx(height)" in shader and "dFdy(height)" in shader)
    def test_the_shot_is_retimed(self):
        # 1. The default end follows the shared clock.
        self.assertNotIn("default=960",pathlib.Path('film.py').read_text())
    def test_no_incoming_streaks_or_luminous_foot_rings(self):
        # 2. Remove cyan trails and stationary luminous pulses.
        self.assertFalse("if(incoming" in pathlib.Path("src/land.hpp").read_text() or "abs(arc)" in pathlib.Path("src/ground.frag").read_text())
    def test_rain_and_kicked_spray_are_distinct(self):
        # 2. Fine mist follows force of a footfall.
        self.assertIn('spray(',pathlib.Path('src/land.hpp').read_text())
    def test_heel_roll_precedes_release(self):
        # 3. Negative pitch on the heel, flat, then positive on the toe.
        a=np.loadtxt('build/path.txt')
        self.assertTrue(all(a[k,10+i%2]<-.07 and abs(a[k+7,10+i%2])<.001 and a[k+20,10+i%2]>.14 for i,k in enumerate(json.loads(pathlib.Path('cues.json').read_text())['steps'][:-1])))
    def test_load_moves_to_the_supporting_side(self):
        # 3. Flat contact is followed by vertical recovery.
        a=np.loadtxt('build/path.txt')
        self.assertTrue(all((2*(i%2)-1)*a[k+8,12]>.039 and a[k+11,13]-a[k+2,13]>.03 for i,k in enumerate(json.loads(pathlib.Path('cues.json').read_text())['steps'][:-1])))
    def test_the_free_hand_swings_before_reaching(self):
        # 3. Local wrist excursion with the chest held still.
        self.assertGreater(np.ptp(np.loadtxt('build/path.txt')[90:180,14]),.29)
    def test_armoured_stature_matches_trailer_landmarks(self):
        # 3. Crown to ground, outside shoulder span, helmet height, buckle and knee.
        h,w,d,b,k=np.loadtxt("build/stature.txt")[:,:5].T
        self.assertTrue(6.9<np.median(h/d)<7.7 and .54<np.median(w/h)<.59 and .56<np.median(b/h)<.62 and .28<np.median(k/h)<.35)
    def test_trailer_time_links_are_present(self):
        # 6.
        s=pathlib.Path("References.md").read_text(encoding="utf8")
        self.assertTrue("TgxVQRTXtz0&t=105s" in s and "cjfIU4edfdg&t=34s" in s)
    def test_loose_cloth_follows_the_moving_thigh(self):
        # 3. Cover the exposed waist junction with a weighted garment.
        self.assertIn("tabard(",pathlib.Path('src/action.hpp').read_text())
    def test_knees_and_elbows_are_encased(self):
        # 3. Anatomical plated guards cover the simple pivots.
        self.assertTrue('greave(' in pathlib.Path('src/armour.hpp').read_text() and 'vambrace(' in pathlib.Path('src/action.hpp').read_text())
    def test_no_luminous_geometry_can_stand_by_the_road(self):
        # 2. Keep the warm sky separate from road geometry.
        land=pathlib.Path('src/land.hpp').read_text().split('void streak')[0]
        self.assertTrue(all(x not in land for x in ['crosses(', 'grave(', 'gate(', 'site.at(', 'beacon(']) and 'foundry(' in land)
    def test_cloud_covers_the_ring_during_the_advance(self):
        # 7. No hard hot halo behind the shoulders.
        self.assertLess(max(np.sum(frame(i)[:300,:,1]>160) for i in [176,199,235]),3600)
    def test_blue_storm_is_cooler_than_the_opening(self):
        # 7. Keep neutral surfaces in a cold shadow, with separation in the middle tones.
        r,g,b=frame(199).mean(axis=(0,1))
        self.assertTrue(b>r*1.14 and g>r*1.09 and 24<g<62)
    def test_the_first_flash_reaches_the_far_arm_and_mist(self):
        # 7. Offset to the right of the core. Warm light must also change this patch.
        self.assertGreater((frame(246)-frame(245))[224:443,728:888,0].mean(),36)
    def test_warm_core_is_compact(self):
        # 7. Avoid a glowing orange rod on the forward pass.
        r,g,b=frame(249).transpose(2,0,1)
        self.assertLess(np.sum((r>222)&(g>153)&(b<130)),2380)
    def test_final_trailer_notes_include_both_lighting_setups(self):
        # 7.
        s=pathlib.Path("References.md").read_text(encoding="utf8")
        self.assertTrue("AEGP8Vi6_k4&t=6s" in s and "AEGP8Vi6_k4&t=44s" in s)
    def test_shoulders_are_swept_shells(self):
        # 8. Eliminate the closed lathed bell and applied painted logo.
        a=pathlib.Path('src/harness.hpp').read_text()
        self.assertTrue('pauldron(' in a and 'lathe(p,{{-.224' not in a and 'symbol(C)' not in pathlib.Path('src/world.frag').read_text())
    def test_hood_engraving_and_cables_are_modelled(self):
        # 8.
        a=pathlib.Path("src/harness.hpp").read_text()
        self.assertTrue(all(k in a for k in ["mantle(","inscription(","umbilical("]))
    def test_the_crown_is_sheltered_by_the_mantle(self):
        # 8. Sampled model bounds on neutral walking poses.
        a=np.loadtxt('build/stature.txt')
        self.assertTrue(np.all(a[:,5]>a[:,0]) and 4.4<np.median(a[:,1]/a[:,6])<5.1)
    def test_title_precedes_encoding(self):
        # 12. Composite the two-line brand lockup into the exported frames.
        self.assertIn("sign(",pathlib.Path("film.py").read_text())
    def test_secret_level_observations(self):
        # 9.
        self.assertIn("ncauRK9f75Q",pathlib.Path("References.md").read_text(encoding="utf8"))
    def test_the_carved_gilt_catches_the_storm_light(self):
        # 19.1 Preserve bronze rather than losing all warmth in cool fill.
        def bronze(i):
            r,g,b=frame(i)[:408,435:845,:].transpose(2,0,1)
            return np.sum((r>93)&(g>75)&(r>1.17*b)&(g>1.10*b))
        self.assertGreater(min(bronze(i) for i in [176,199,359]),580)
    def test_raking_light_on_the_suit_reaches_the_final_hero_view(self):
        # 19.1 Broken sky highlights on the silhouette at the end.
        r,g,b=frame(359)[28:383,456:805].transpose(2,0,1)
        self.assertGreater(np.sum((g>133)&(b>135)&(r>92)),480)
    def test_visible_wet_material_is_lit(self):
        # 22. Water must have its own reflection, avoiding the opaque painted look.
        self.assertIn("droplet",pathlib.Path("src/world.frag").read_text())
    def test_gauntlets_have_separate_cobalt_knuckle_shells(self):
        # 19.3. Material IDs for the left and right hands.
        from test_runoff import geometry
        for material in [1.81,1.82]:
            a=geometry(133,material)
            self.assertTrue(len(a)>6000 and np.sum(a[:,8]>.1)>1600 and np.sum(a[:,8]<.034)>500)
    def test_midtone_scratches_read_without_white_speckle(self):
        # 24.1. Retain the fine wear at a brightness appropriate to the new lighting.
        rgb=frame(133)[385:630,380:908]
        r,g,b=rgb.transpose(2,0,1)
        self.assertTrue(np.sum((g>139)&(b>132)&(r>108))<160 and
                        np.sum((g>73)&(g<=139)&(b>73)&(r>57))>420)
    def test_grey_plate_does_not_bleach_on_the_endcard(self):
        # 19.3. This bright rectangular reflection obscured the plate.
        r,g,b=frame(359)[192:307,493:611].transpose(2,0,1)
        self.assertLess(np.mean((g>94)&(b>85)&(r>80)),.125)
    def test_atmospheric_perspective_retains_the_works_during_the_storm(self):
        # 19.3. A narrow, more transparent layer at building height.
        self.assertIn('industrial', pathlib.Path('src/print.frag').read_text())
    def test_medium_shot_uses_the_accepted_palette(self):
        # 19.4 Based on the supplied 05-march image resized to 1280x720.
        r,g,b=frame(133)[50:555,310:970].transpose(2,0,1)
        gold=np.median(r[(r>1.17*b)&(r>1.05*g)&(g>1.1*b)])
        blue=np.median(b[(b>1.35*r)&(b>1.21*g)])
        self.assertTrue(30<np.median(g)<47 and 69<gold<99 and 38<blue<57,
                        (np.median(g),gold,blue))
    def test_overcast_has_deep_shadows_and_sparse_glints(self):
        # 19.4 Dark steel fills most of the centre.
        g=frame(133)[50:555,310:970,1]
        self.assertTrue(.28<np.mean(g<31)<.48 and .0035<np.mean(g>140)<.022,
                        (np.mean(g<31),np.mean(g>140)))
    def test_title_pose_keeps_cobalt_in_shadow(self):
        # 19.4 Preserve blue detail in the final shot.
        r,g,b=frame(359)[50:555,395:885].transpose(2,0,1)
        self.assertLess(np.median(b[(b>1.35*r)&(b>1.21*g)]),53)
    def test_support_fingers_curve_above_the_contact(self):
        # 19.4 Check directly in the rigid reference space of the resting hands.
        from test_runoff import geometry
        h=geometry(133,1.82).copy()
        from film import dll,pose
        import ctypes as ct
        _,clock=pose(133,False)
        count=dll.relief(clock)
        a=np.ctypeslib.as_array((ct.c_float*(13*count)).from_address(dll.vertices())).reshape(count,13)
        m=np.linalg.lstsq(np.c_[a[:,:3],np.ones(count)],a[:,9:12],rcond=None)[0]
        x,y,z=(np.c_[h[:,:3],np.ones(len(h))]@m).T
        self.assertGreater(np.sum((x<-.10)&(y>-.01)&(h[:,8]>.1)),130)
    def test_scuffs_on_graphite_dont_become_white_paint(self):
        # 19.5. Reserve the high intensity reflections for isolated glints.
        self.assertLess(np.sum(frame(133)[385:630,380:908,1]>177),185)
    def test_hero_pose_preserves_a_short_shutter_through_the_grip(self):
        # 19.6. Observe the actual temporal samples up to the end of the hero pose.
        from film import Projector
        from types import SimpleNamespace
        for f in [126,133,143]:
            samples=[]
            def stop():
                raise StopIteration
            device=SimpleNamespace(negative=SimpleNamespace(clear=lambda:None),
                                   expose=lambda t,w:samples.append(t-f),print=SimpleNamespace(use=stop))
            with self.assertRaises(StopIteration):
                Projector.frame(device,f,6)
            self.assertTrue(.065<max(samples)<.14 and np.diff(samples).max()<.03, samples)
    def test_encoded_hero_pose_has_the_approved_shadow_density(self):
        # 19.6. Check actual MP4 frames with motion and compression.
        self.density("Acid-March-15.mp4",133)
    def density(self,path,index):
        from imageio_ffmpeg import get_ffmpeg_exe
        image=subprocess.check_output([get_ffmpeg_exe(),'-loglevel','error','-ss',str(index/24-.00005),'-i',path,
            '-vf','scale=1280:720:flags=lanczos','-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'],timeout=30)
        r,g,b=np.frombuffer(image,np.uint8).reshape((720,1280,3))[50:555,310:970].transpose(2,0,1)
        gold=np.median(r[(r>1.17*b)&(r>1.05*g)&(g>1.1*b)])
        blue=np.median(b[(b>1.35*r)&(b>1.21*g)])
        self.assertTrue(30<np.median(g)<47 and 69<gold<99 and 38<blue<57 and
                        .28<np.mean(g<31)<.48 and .0035<np.mean(g>140)<.022,
                        (np.median(g),gold,blue,np.mean(g<31),np.mean(g>140)))
    def test_steel_flecks_dim_in_the_rain_curtain(self):
        # 24.1. Point contrast is measured against the immediate neighbourhood.
        for i in [121,126,130,133,136,139]:
            r,g,b=frame(i)[50:555,310:970].transpose(2,0,1)
            silver=(r>.57*g)&(r<1.17*g)&(b>.90*g)&(g>114)
            peak=g[1:-1,1:-1]-(g[2:,1:-1]+g[:-2,1:-1]+g[1:-1,2:]+g[1:-1,:-2])*.25
            self.assertLess(np.sum(silver[1:-1,1:-1]&(peak>54)),680,i)
    def test_rain_and_helmet_move_behind_stationary_letters(self):
        # 23.1. Check the actual title mask, not just changing frame checksums.
        self.ending('Acid-March-15.mp4')
    def ending(self,path):
        from imageio_ffmpeg import get_ffmpeg_exe
        raw=subprocess.check_output([get_ffmpeg_exe(),'-v','error','-ss','15','-i',path,
            '-vf','scale=640:360','-pix_fmt','gray','-an','-f','rawvideo','-'],timeout=60)
        a=np.frombuffer(raw,np.uint8).reshape((72,360,640))
        typeface=a[:,260:334,125:516]>163
        motion=np.abs(np.diff(a[:,45:225,221:421].astype(float),axis=0)).mean(axis=(1,2))
        anchor=np.count_nonzero(typeface.all(axis=0))/np.count_nonzero(typeface.any(axis=0))
        self.assertTrue(anchor>.84 and motion.min()>.44,(anchor,motion.min()))
