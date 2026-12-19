const CARDS={
 "close": {
  "1": "views/flight-close-0001.webp",
  "289": "views/flight-close-0289.webp",
  "373": "views/flight-close-0373.webp",
  "517": "views/flight-close-0517.webp"
 },
 "closeLow": {
  "373": "views/flight-closeLow-0373.webp"
 },
 "console": {
  "337": "views/flight-console-0337.webp"
 },
 "forward": {
  "1": "views/flight-forward-0001.webp",
  "373": "views/flight-forward-0373.webp",
  "517": "views/flight-forward-0517.webp"
 },
 "forwardLow": {
  "373": "views/flight-forwardLow-0373.webp"
 },
 "leftEye": {
  "373": "views/flight-leftEye-0373.webp"
 },
 "panel": {
  "373": "views/flight-panel-0373.webp"
 },
 "panelLow": {
  "373": "views/flight-panelLow-0373.webp"
 },
 "rightEye": {
  "373": "views/flight-rightEye-0373.webp"
 },
 "wide": {
  "589": "views/flight-wide-0589.webp"
 },
 "forwardPreview": {
  "1": "views/cockpit-forward-0001.webp",
  "373": "views/cockpit-forward-0373.webp",
  "589": "views/cockpit-forward-0589.webp"
 },
 "panelPreview": {
  "1": "views/cockpit-panel-0001.webp",
  "289": "views/cockpit-panel-0289.webp",
  "373": "views/cockpit-panel-0373.webp",
  "517": "views/cockpit-panel-0517.webp"
 },
 "high": {
  "373": "views/lift-high-0373.webp"
 },
 "previous": {
  "373": "views/prior-panel-0373.webp"
 },
 "hingeL": {
  "373": "views/exterior-hingeL-0373.webp"
 },
 "hingeR": {
  "373": "views/exterior-hingeR-0373.webp"
 },
 "downR": {
  "250": "views/exterior-downR-0250.webp",
  "251": "views/exterior-downR-0251.webp",
  "264": "views/exterior-downR-0264.webp",
  "265": "views/exterior-downR-0265.webp",
  "289": "views/exterior-downR-0289.webp",
  "313": "views/exterior-downR-0313.webp",
  "314": "views/exterior-downR-0314.webp",
  "315": "views/exterior-downR-0315.webp",
  "316": "views/exterior-downR-0316.webp",
  "490": "views/exterior-downR-0490.webp",
  "491": "views/exterior-downR-0491.webp",
  "492": "views/exterior-downR-0492.webp",
  "493": "views/exterior-downR-0493.webp",
  "517": "views/exterior-downR-0517.webp",
  "541": "views/exterior-downR-0541.webp",
  "542": "views/exterior-downR-0542.webp",
  "555": "views/exterior-downR-0555.webp",
  "556": "views/exterior-downR-0556.webp"
 },
 "track": {
  "250": "views/step-panel-0250.webp",
  "251": "views/step-panel-0251.webp",
  "264": "views/step-panel-0264.webp",
  "265": "views/step-panel-0265.webp",
  "289": "views/step-panel-0289.webp",
  "313": "views/step-panel-0313.webp",
  "314": "views/step-panel-0314.webp",
  "315": "views/step-panel-0315.webp",
  "316": "views/step-panel-0316.webp",
  "490": "views/step-panel-0490.webp",
  "491": "views/step-panel-0491.webp",
  "492": "views/step-panel-0492.webp",
  "493": "views/step-panel-0493.webp",
  "517": "views/step-panel-0517.webp",
  "541": "views/step-panel-0541.webp",
  "542": "views/step-panel-0542.webp",
  "555": "views/step-panel-0555.webp",
  "556": "views/step-panel-0556.webp"
 }
};
const STOPS=[1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49, 52, 55, 58, 61, 64, 67, 70, 73, 76, 79, 82, 85, 88, 91, 94, 97, 100, 103, 106, 109, 112, 115, 118, 121, 124, 127, 130, 133, 136, 139, 142, 145, 148, 151, 154, 157, 160, 163, 166, 169, 172, 175, 178, 181, 184, 187, 190, 193, 196, 199, 202, 205, 208, 211, 214, 217, 220, 223, 226, 229, 232, 235, 238, 241, 244, 247, 250, 251, 253, 256, 259, 262, 264, 265, 268, 271, 274, 277, 280, 283, 286, 289, 292, 295, 298, 301, 304, 307, 310, 313, 314, 315, 316, 319, 322, 325, 328, 331, 334, 337, 340, 343, 346, 349, 352, 355, 358, 361, 364, 367, 370, 373, 376, 379, 382, 385, 388, 391, 394, 397, 400, 403, 406, 409, 412, 415, 418, 421, 424, 427, 430, 433, 436, 439, 442, 445, 448, 451, 454, 457, 460, 463, 466, 469, 472, 475, 478, 481, 484, 487, 490, 491, 492, 493, 496, 499, 502, 505, 508, 511, 514, 517, 520, 523, 526, 529, 532, 535, 538, 541, 542, 544, 547, 550, 553, 555, 556, 559, 562, 565, 568, 571, 574, 577, 580, 583, 586, 589, 592, 595, 598, 601, 604, 607, 610, 613, 616, 619, 622, 625, 628, 631, 634, 637, 640, 641, 643, 646, 649, 652, 655, 657, 658, 661, 664, 667, 670, 673];
