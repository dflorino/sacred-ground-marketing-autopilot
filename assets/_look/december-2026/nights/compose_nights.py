#!/usr/bin/env python3
"""LOOK only — celestial nights. Real storefront + world behind. Do not upload.

Founder Nov 29 2026: do one future night with Minions popping out above
the roof line of storefront 21718. Date: 4/4 Portal (Sun Apr 4 2027).
Mute test: they are already peeking. Do not put them on KEEP plates.

Founder Nov 29 2026: astrology on the roof is REAL and living, like the
Leo roaring lion — not grey stone statues. Keep that going.

Founder Nov 29 2026: NO beige / cream footer on night plates. Full 4:5
photo. Gold title on the stone. Gold website + phone on the brick.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LOOK = Path(__file__).resolve().parent
SCENES = LOOK / "scenes"
ROOT = Path(__file__).resolve().parents[4]
LOGO = ROOT / "config/brand/sacred-ground-logo-circle-transparent.png"
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
OPTIMA = "/System/Library/Fonts/Optima.ttc"

W, H = 1080, 1350
FOOTER_H = 0
PHOTO_H = H
CREAM = (245, 236, 214)
INK = (18, 14, 12)
GOLD = (238, 191, 42)
AWNING_TYPE = (248, 244, 236)
CONTACT = "shopsacredground.com  ·  847-749-3922"

JOBS = [
    {
        "src": "n-hanukkah-dec4.jpg",
        "dest": "n-dec4-hanukkah.jpg",
        "title": "First Night",
        "crop_top": 60,
        "title_y": 36,
        "lift_lower": 1.12,
        "lift_band": 220,
        "skip": True,
    },
    {
        "src": "n-hanukkah-dec5.jpg",
        "dest": "n-dec5-hanukkah.jpg",
        "title": "Second Night",
        "crop_top": 360,
        "title_y": 28,
        "lift_lower": 1.08,
        "lift_band": 180,
        "skip": True,
    },
    {
        "src": "n-hanukkah-dec6.jpg",
        "dest": "n-dec6-hanukkah.jpg",
        "title": "Eight Lights",
        "crop_top": 80,
        "title_y": 630,
        "lift_lower": 1.10,
        "lift_band": 220,
        "skip": True,
    },
    {
        "src": "n-hanukkah-dec7.jpg",
        "dest": "n-dec7-hanukkah.jpg",
        "title": "Fourth Night",
        "crop_top": 80,
        "title_y": 36,
        "lift_lower": 1.10,
        "lift_band": 200,
        "skip": True,
    },
    {
        "src": "n-hanukkah-dec8.jpg",
        "dest": "n-dec8-hanukkah.jpg",
        "title": "Fifth Night",
        "crop_top": 40,
        "title_y": 36,
        "lift_lower": 1.10,
        "lift_band": 200,
        "skip": True,
    },
    {
        "src": "n-combo-dec8-sag-fifth-v2.jpg",
        "dest": "n-dec8-sag-fifth.jpg",
        "title": "Fifth Night  ·  New Moon Sag",
        "crop_top": 0,
        "title_y": 548,
        "lift_lower": 1.10,
        "lift_band": 200,
        "skip": True,
        "note": "Founder Dec 1 KEEP: Fifth Night + New Moon Sag on one plate.",
    },
    {
        "src": "n-hanukkah-dec9.jpg",
        "dest": "n-dec9-hanukkah.jpg",
        "title": "Sixth Night",
        "crop_top": 0,
        "title_y": 36,
        "lift_lower": 1.08,
        "lift_band": 180,
        "skip": True,
    },
    {
        "src": "n-hanukkah-dec10.jpg",
        "dest": "n-dec10-hanukkah.jpg",
        "title": "Seventh Night",
        "crop_top": 0,
        "title_y": 36,
        "lift_lower": 1.12,
        "lift_band": 220,
        "skip": True,
    },
    {
        "src": "n-hanukkah-dec11.jpg",
        "dest": "n-dec11-hanukkah.jpg",
        "title": "Eighth Night",
        "crop_top": 0,
        "title_y": 36,
        "lift_lower": 1.12,
        "lift_band": 220,
        "skip": True,
    },
    {
        "src": "n-combo-dec11-portal-eighth.jpg",
        "dest": "n-dec11-portal-eighth.jpg",
        "title": "Eighth Night",
        "fit": "condense",
        "world_start": 0,
        "world_end": 500,
        "world_scale": 0.80,
        "keep_fascia": 88,
        "awning": 640,
        "shop_end": 1120,
        "title_y": 568,
        "lift_lower": 1.08,
        "lift_band": 180,
        "skip": True,
        "note": "Founder Dec 1 KEEP: Eighth Night + 12/12 portal on one plate. Stamp 12/12 Portal as line 2.",
    },
    {
        "src": "n3-dec9.jpg",
        "dest": "n-dec9-newmoon-sag.jpg",
        "title": "New Moon in Sagittarius",
        "date": "Wed Dec 9  ·  #1 Chicagoland",
        "crop_top": 240,
        "title_y": 36,
        "skip": True,
    },
    {
        "src": "n3-dec13.jpg",
        "dest": "n-dec13-geminids.jpg",
        "title": "Geminids",
        "date": "Sun Dec 13  ·  #1 Chicagoland",
        "crop_top": 200,
        "title_y": 36,
        "skip": True,
    },
    {
        "src": "n3-dec21.jpg",
        "dest": "n-dec21-solstice.jpg",
        "title": "Winter Solstice",
        "date": "Mon Dec 21  ·  #1 Chicagoland",
        "crop_top": 160,
        "title_y": 36,
        "skip": True,
    },
    {
        "src": "n4-dec23.jpg",
        "dest": "n-dec23-fullmoon-cancer.jpg",
        "title": "Full Moon in Cancer",
        "date": "Wed Dec 23  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 36,
        "world_end": 288,
        "world_scale": 1.0,
        "awning": 498,
        "shop_end": 1260,
        "title_y": 505,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n4-jan8.jpg",
        "dest": "n-jan8-newmoon-cap.jpg",
        "title": "New Moon in Capricorn",
        "date": "Fri Jan 8  ·  #1 Chicagoland",
        "fit": "condense",
        "world_end": 418,
        "awning": 572,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n4-feb1.jpg",
        "dest": "n-feb1-imbolc.jpg",
        "title": "Imbolc",
        "date": "Mon Feb 1  ·  #1 Chicagoland",
        "fit": "condense",
        "world_end": 355,
        "awning": 528,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n5-feb6.jpg",
        "dest": "n-feb6-solar-eclipse-aquarius.jpg",
        "title": "Solar Eclipse in Aquarius",
        "date": "Sat Feb 6  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 250,
        "world_scale": 1.0,
        "awning": 576,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n5-feb20.jpg",
        "dest": "n-feb20-lunar-eclipse-virgo.jpg",
        "title": "Lunar Eclipse in Virgo",
        "date": "Sat Feb 20  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 16,
        "world_end": 292,
        "world_scale": 1.0,
        "awning": 576,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n5-mar20.jpg",
        "dest": "n-mar20-spring-equinox.jpg",
        "title": "Spring Equinox",
        "date": "Sat Mar 20  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 688,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n6-apr4-minions.jpg",
        "dest": "n-apr4-portal-minions.jpg",
        "title": "4/4 Portal",
        "date": "Sun Apr 4  ·  #1 Chicagoland",
        "fit": "condense",
        "world_scale": 1.0,
        "shop_end": 1260,
        "title_fill": GOLD,
        "note": "Minions already popping over the roof of 21718. Generate when ML Image is up.",
        "skip": True,
    },
    {
        "src": "n6-mar22.jpg",
        "dest": "n-mar22-fullmoon-libra.jpg",
        "title": "Full Moon in Libra",
        "date": "Mon Mar 22  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 268,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n6-apr6.jpg",
        "dest": "n-apr6-newmoon-aries.jpg",
        "title": "New Moon in Aries",
        "date": "Tue Apr 6  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 250,
        "world_scale": 1.0,
        "awning": 544,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n6-apr20.jpg",
        "dest": "n-apr20-fullmoon-scorpio.jpg",
        "title": "Full Moon in Scorpio",
        "date": "Tue Apr 20  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 456,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n7-apr22.jpg",
        "dest": "n-apr22-lyrids.jpg",
        "title": "Lyrids",
        "date": "Thu Apr 22  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 280,
        "world_scale": 1.0,
        "awning": 672,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n7-may1.jpg",
        "dest": "n-may1-beltane.jpg",
        "title": "Beltane",
        "date": "Sat May 1  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 544,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n7-may6.jpg",
        "dest": "n-may6-newmoon-taurus.jpg",
        "title": "New Moon in Taurus",
        "date": "Thu May 6  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n8-jun4.jpg",
        "dest": "n-jun4-newmoon-gemini.jpg",
        "title": "New Moon in Gemini",
        "date": "Fri June 4  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_y": 385,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n8-jun18.jpg",
        "dest": "n-jun18-fullmoon-sag.jpg",
        "title": "Full Moon in Sagittarius",
        "date": "Fri June 18  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_y": 555,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n8-jun21.jpg",
        "dest": "n-jun21-solstice.jpg",
        "title": "Summer Solstice",
        "date": "Mon June 21  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 634,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n9-jul3.jpg",
        "dest": "n-jul3-newmoon-cancer.jpg",
        "title": "New Moon in Cancer",
        "date": "Sat July 3  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_y": 395,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n9-jul7.jpg",
        "dest": "n-jul7-portal.jpg",
        "title": "7/7 Portal",
        "date": "Wed July 7  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n9-jul18.jpg",
        "dest": "n-jul18-lunar-eclipse-cap.jpg",
        "title": "Lunar Eclipse in Capricorn",
        "date": "Sun July 18  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 20,
        "world_end": 545,
        "world_scale": 1.0,
        "awning": 625,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n10-jul30.jpg",
        "dest": "n-jul30-aquariids.jpg",
        "title": "Delta Aquariids",
        "date": "Fri July 30  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 600,
        "world_scale": 0.667,
        "awning": 680,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n10-aug1.jpg",
        "dest": "n-aug1-lughnasadh.jpg",
        "title": "Lughnasadh",
        "date": "Sun August 1  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 520,
        "world_scale": 0.77,
        "awning": 600,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n10-aug2.jpg",
        "dest": "n-aug2-solar-eclipse-leo.jpg",
        "title": "Solar Eclipse in Leo",
        "date": "Mon August 2  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 400,
        "world_scale": 1.0,
        "awning": 480,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n11-aug8.jpg",
        "dest": "n-aug8-lions-gate.jpg",
        "title": "8/8 Lion's Gate",
        "date": "Sun August 8  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 680,
        "world_scale": 0.588,
        "awning": 750,
        "shop_end": 1260,
        "title_y": 500,
        "title_fill": INK,
        "skip": True,
    },
    {
        "src": "n11-aug12.jpg",
        "dest": "n-aug12-perseids.jpg",
        "title": "Perseids",
        "date": "Thu August 12  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 580,
        "world_scale": 0.69,
        "awning": 590,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n11-aug17.jpg",
        "dest": "n-aug17-lunar-eclipse-aquarius.jpg",
        "title": "Lunar Eclipse in Aquarius",
        "date": "Tue August 17  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 530,
        "world_scale": 0.755,
        "awning": 660,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n12-aug31.jpg",
        "dest": "n-aug31-blackmoon-virgo.jpg",
        "title": "Black Moon in Virgo",
        "date": "Tue August 31  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 80,
        "world_end": 480,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n12-sep9.jpg",
        "dest": "n-sep9-portal.jpg",
        "title": "9/9 Portal",
        "date": "Thu September 9  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 470,
        "world_scale": 0.85,
        "awning": 480,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n12-sep15.jpg",
        "dest": "n-sep15-fullmoon-pisces.jpg",
        "title": "Full Moon in Pisces",
        "date": "Wed September 15  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 500,
        "world_scale": 1.0,
        "awning": 620,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n13-sep23.jpg",
        "dest": "n-sep23-autumn-equinox.jpg",
        "title": "Autumn Equinox",
        "date": "Thu September 23  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 480,
        "world_scale": 0.833,
        "awning": 620,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n13-sep29.jpg",
        "dest": "n-sep29-newmoon-libra.jpg",
        "title": "New Moon in Libra",
        "date": "Wed September 29  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 100,
        "world_end": 580,
        "world_scale": 1.0,
        "awning": 660,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n13-oct2.jpg",
        "dest": "n-oct2-guardian-angels.jpg",
        "title": "Guardian Angels",
        "date": "Sat October 2  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 400,
        "world_scale": 1.0,
        "awning": 480,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n14-oct10.jpg",
        "dest": "n-oct10-portal.jpg",
        "title": "10/10 Portal",
        "date": "Sun October 10  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 480,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n14-oct15.jpg",
        "dest": "n-oct15-fullmoon-aries.jpg",
        "title": "Full Moon in Aries",
        "date": "Fri October 15  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 380,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n14-oct21.jpg",
        "dest": "n-oct21-orionids.jpg",
        "title": "Orionids",
        "date": "Thu October 21  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 480,
        "world_scale": 1.0,
        "awning": 640,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n15-oct28.jpg",
        "dest": "n-oct28-diwali.jpg",
        "title": "Diwali",
        "date": "Thu October 28  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 430,
        "world_scale": 1.0,
        "awning": 680,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n15-oct29.jpg",
        "dest": "n-oct29-newmoon-scorpio.jpg",
        "title": "New Moon in Scorpio",
        "date": "Fri October 29  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 440,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_y": 12,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n15-oct31.jpg",
        "dest": "n-oct31-samhain.jpg",
        "title": "Samhain",
        "date": "Sun October 31  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 440,
        "world_scale": 0.91,
        "awning": 580,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n16-nov11.jpg",
        "dest": "n-nov11-portal.jpg",
        "title": "11/11 Portal",
        "date": "Thu November 11  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 280,
        "world_scale": 1.0,
        "awning": 420,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n16-nov13.jpg",
        "dest": "n-nov13-fullmoon-taurus.jpg",
        "title": "Full Moon in Taurus",
        "date": "Sat November 13  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 580,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n16-nov17.jpg",
        "dest": "n-nov17-leonids.jpg",
        "title": "Leonids",
        "date": "Wed November 17  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 400,
        "world_scale": 1.0,
        "awning": 600,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n17-nov27.jpg",
        "dest": "n-nov27-newmoon-sag.jpg",
        "title": "New Moon in Sagittarius",
        "date": "Sat November 27  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 400,
        "world_scale": 1.0,
        "awning": 600,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n17-dec12.jpg",
        "dest": "n-dec12-portal.jpg",
        "title": "12/12 Portal",
        "date": "Sun December 12  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 280,
        "world_scale": 1.0,
        "awning": 440,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n17-dec13.jpg",
        "dest": "n-dec13-fullmoon-gemini.jpg",
        "title": "Full Moon in Gemini",
        "date": "Mon December 13  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 400,
        "world_scale": 1.0,
        "awning": 580,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n18-dec21.jpg",
        "dest": "n-dec21-solstice-2027.jpg",
        "title": "Winter Solstice",
        "date": "Tue December 21  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 280,
        "world_scale": 1.0,
        "awning": 560,
        "shop_end": 1260,
        "title_y": 16,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n18-dec27.jpg",
        "dest": "n-dec27-newmoon-cap.jpg",
        "title": "New Moon in Capricorn",
        "date": "Mon December 27  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n18-dec31.jpg",
        "dest": "n-dec31-nye.jpg",
        "title": "New Year's Eve",
        "date": "Fri December 31  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 320,
        "world_scale": 1.0,
        "awning": 480,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n19-jan2.jpg",
        "dest": "n-jan2-introvert.jpg",
        "title": "World Introvert Day",
        "date": "Sat January 2  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "lift_lower": 1.7,
        "lift_band": 280,
        "skip": True,
    },
    {
        "src": "n19-jan10.jpg",
        "dest": "n-jan10-houseplants.jpg",
        "title": "Houseplant Day",
        "date": "Sun January 10  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 280,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n19-jan13.jpg",
        "dest": "n-jan13-dream.jpg",
        "title": "Make Your Own Dream Come True",
        "date": "Wed January 13  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n20-jan24.jpg",
        "dest": "n-jan24-education.jpg",
        "title": "International Day of Education",
        "date": "Sun January 24  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n20-jan28.jpg",
        "dest": "n-jan28-peaceful.jpg",
        "title": "Peaceful Coexistence",
        "date": "Thu January 28  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_y": 372,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n20-jan29.jpg",
        "dest": "n-jan29-puzzle.jpg",
        "title": "Puzzle Day",
        "date": "Fri January 29  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 340,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_y": 430,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n23-feb13.jpg",
        "dest": "n-feb13-galentines.jpg",
        "title": "Galentine's Day",
        "date": "Sat February 13  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_y": 418,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n21-feb14.jpg",
        "dest": "n-feb14-sound.jpg",
        "title": "World Sound Healing Day",
        "date": "Sun February 14  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 320,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "contact_fill": INK,
        "skip": True,
    },
    {
        "src": "n25-feb17.jpg",
        "dest": "n-feb17-kindness.jpg",
        "title": "Random Acts of Kindness",
        "date": "Wed February 17  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 110,
        "world_scale": 1.0,
        "keep_fascia": 0,
        "awning": 520,
        "shop_end": 1376,
        "title_y": 48,
        "title_fill": GOLD,
        "skip": True,
    },
    {
        "src": "n22-jan11.jpg",
        "dest": "n-jan11-111.jpg",
        "title": "111 Portal",
        "date": "Mon January 11  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 320,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_fill": GOLD,
        "contact_fill": INK,
        "skip": True,
    },
    {
        "src": "n22-jan21.jpg",
        "dest": "n-jan21-hugging.jpg",
        "title": "Hugging Day",
        "date": "Thu January 21  ·  #1 Chicagoland",
        "fit": "condense",
        "world_start": 0,
        "world_end": 300,
        "world_scale": 1.0,
        "awning": 500,
        "shop_end": 1260,
        "title_y": 372,
        "title_fill": GOLD,
        "skip": True,
    },
]


def bold(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=0)


def medium(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(AVENIR, size, index=5)


def optima(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(OPTIMA, size, index=0)


def _row_rgb(rgb: Image.Image, y: int, x0: int, x1: int) -> tuple[float, float, float, float]:
    sl = rgb.crop((x0, y, x1, min(rgb.size[1], y + 1)))
    px = list(sl.getdata())
    n = len(px) or 1
    r = sum(p[0] for p in px) / n
    g = sum(p[1] for p in px) / n
    b = sum(p[2] for p in px) / n
    luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return r, g, b, luma


def stone_title_y(photo: Image.Image, line_h: int = 56) -> int:
    """Headline sits in the middle of the light stone fascia above the awning.

    Founder Nov 29 2026: gold in the sky gets lost. Put the line on the
    white brick above the awning.
    """
    rgb = photo.convert("RGB")
    w, h = rgb.size
    x0, x1 = int(w * 0.38), int(w * 0.84)
    y0, y1 = int(h * 0.38), int(h * 0.80)
    run = 0
    run_start = None
    awning_top = None
    for y in range(y0, y1):
        r, g, b, luma = _row_rgb(rgb, y, x0, x1)
        navy = luma < 85 and b > r + 6 and b > 35
        if navy:
            if run == 0:
                run_start = y
            run += 1
            if run >= 28:
                awning_top = run_start
                break
        else:
            run = 0
            run_start = None
    if awning_top is None:
        return max(40, int(h * 0.42))
    stone_top = awning_top
    y = awning_top - 1
    while y > 40:
        _, _, _, luma = _row_rgb(rgb, y, x0, x1)
        if luma >= 95:
            stone_top = y
            y -= 1
            continue
        break
    mid = (stone_top + awning_top) // 2
    return max(stone_top + 8, mid - line_h // 2)


def fit_cover(im: Image.Image, w: int, h: int, crop_top: int | None = None) -> Image.Image:
    im = im.convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - w) // 2
    extra = max(0, nh - h)
    top = 0 if crop_top is None else max(0, min(crop_top, extra))
    return im.crop((left, top, left + w, top + h))


def fit_condense(im: Image.Image, w: int, h: int, job: dict) -> tuple[Image.Image, int]:
    """Full night sky, condensed. Shop down to the brick sidewalk.

    Founder Nov 29 2026: do not crop the sky off, and do not crop the
    sidewalk off. Squeeze the empty stone fascia instead.
    """
    im = im.convert("RGB")
    src_w, src_h = im.size
    world_start = int(job.get("world_start") or 0)
    world_end = int(job["world_end"])
    awning = int(job["awning"])
    shop_end = min(src_h, int(job.get("shop_end") or src_h))
    keep_fascia = int(job["keep_fascia"]) if job.get("keep_fascia") is not None else 80
    world = im.crop((0, world_start, src_w, world_end))
    world_scale = float(job.get("world_scale") if job.get("world_scale") is not None else 0.70)
    if world_scale >= 0.99:
        world_h = world.size[1]
    else:
        world_h = max(250, int(world.size[1] * world_scale))
        world = world.resize((src_w, world_h), Image.Resampling.LANCZOS)
    shop = im.crop((0, awning, src_w, shop_end))
    stacked = Image.new("RGB", (src_w, world_h + keep_fascia + shop.size[1]))
    stacked.paste(world, (0, 0))
    if keep_fascia > 0:
        stone = im.crop((0, max(0, awning - keep_fascia), src_w, awning))
        if stone.size[1] != keep_fascia:
            stone = stone.resize((src_w, keep_fascia), Image.Resampling.LANCZOS)
        stacked.paste(stone, (0, world_h))
    stacked.paste(shop, (0, world_h + keep_fascia))
    scale = w / stacked.size[0]
    nh = int(stacked.size[1] * scale + 0.5)
    stacked = stacked.resize((w, nh), Image.Resampling.LANCZOS)
    if nh > h:
        stacked = stacked.crop((0, 0, w, h))
    elif nh < h:
        canvas = Image.new("RGB", (w, h), stacked.getpixel((w // 2, nh - 1)))
        canvas.paste(stacked, (0, 0))
        stacked = canvas
    title_y = int(world_h * scale + keep_fascia * scale * 0.28)
    print(f"  condense world_h={world_h} shop={shop.size[1]} scale={scale:.3f} title_y={title_y}")
    return stacked, title_y


def text_w(draw: ImageDraw.ImageDraw, text: str, fnt) -> int:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def center(draw, y, text, fnt, fill):
    box = draw.textbbox((0, 0), text, font=fnt)
    x = (W - (box[2] - box[0])) / 2
    draw.text((x, y - box[1]), text, font=fnt, fill=fill)


def stamp_awning(photo: Image.Image, spec: dict) -> None:
    draw = ImageDraw.Draw(photo)
    fnt = optima(int(spec["size"]))
    text = "SACRED GROUND"
    tracking = -1.6
    widths = [text_w(draw, ch, fnt) if ch != " " else int(spec["size"] * 0.28) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = spec["cx"] - total / 2
    y = spec["cy"]
    for ch, cw in zip(text, widths):
        if ch != " ":
            draw.text((x, y), ch, font=fnt, fill=AWNING_TYPE)
        x += cw + tracking


def paste_logo(canvas: Image.Image) -> None:
    logo = Image.open(LOGO).convert("RGBA")
    lw = int(W * 0.12)
    logo = logo.resize((lw, lw), Image.Resampling.LANCZOS)
    logo.putalpha(logo.split()[3].point(lambda p: int(p * 0.85)))
    canvas.paste(logo, (18, H - lw - 28), logo)


def lift_lower(photo: Image.Image, gain: float, band: int) -> Image.Image:
    """Feathered warm lift on the brick so gold contact has light.

    Night plates stay night. This is sidewalk light, not a cream band.
    """
    im = photo.convert("RGB")
    w, h = im.size
    band = max(40, min(band, h // 2))
    px = im.load()
    top = h - band
    extra_r = 1.06
    extra_b = 0.88
    for y in range(top, h):
        t = (y - top) / band
        t = t * t
        g = 1.0 + (gain - 1.0) * t
        for x in range(w):
            r, gc, b = px[x, y]
            nr = min(255, int(r * g * extra_r))
            ng = min(255, int(gc * g))
            nb = min(255, int(b * g * extra_b))
            px[x, y] = (nr, ng, nb)
    return im


def stamp_contact(photo: Image.Image, fill=GOLD) -> None:
    """Website + phone on the brick. No beige band.

    Gold on dark brick. Black (INK) when the sidewalk is already gold-lit.
    """
    draw = ImageDraw.Draw(photo)
    center(draw, H - 62, CONTACT, bold(36), tuple(fill))


def compose(job: dict) -> Path:
    src = Image.open(SCENES / job["src"])
    title_y_auto = None
    if job.get("fit") == "condense":
        photo, title_y_auto = fit_condense(src, W, PHOTO_H, job)
    else:
        photo = fit_cover(src, W, PHOTO_H, crop_top=job.get("crop_top"))
    if job.get("lift_lower"):
        photo = lift_lower(
            photo,
            gain=float(job["lift_lower"]),
            band=int(job.get("lift_band") or 240),
        )
    draw = ImageDraw.Draw(photo)
    for cover in job.get("cover") or []:
        draw.rectangle(cover["box"], fill=tuple(cover["fill"]))
    if isinstance(job.get("awning"), dict):
        stamp_awning(photo, job["awning"])
    title = job.get("title") or ""
    if title:
        if job.get("title_y") is not None:
            y = int(job["title_y"])
        elif title_y_auto is not None:
            y = title_y_auto
        elif job.get("title_on_stone"):
            y = stone_title_y(photo)
        else:
            y = int(job.get("title_y") or 40)
        fill = tuple(job.get("title_fill") or GOLD)
        center(draw, y, title, bold(52), fill)
        print(f"  title_y={y} {job['dest']}")
    paste_logo(photo)
    stamp_contact(photo, fill=job.get("contact_fill") or GOLD)
    dest = LOOK / job["dest"]
    photo.convert("RGB").save(dest, quality=93, optimize=True)
    print(dest)
    return dest


def main() -> None:
    import sys

    restamp = "--restamp" in sys.argv
    for job in JOBS:
        src = SCENES / (job.get("src") or "")
        if restamp:
            if not src.is_file():
                print(f"  skip missing {job.get('src')} → {job['dest']}")
                continue
        elif job.get("skip"):
            continue
        compose(job)


if __name__ == "__main__":
    main()
