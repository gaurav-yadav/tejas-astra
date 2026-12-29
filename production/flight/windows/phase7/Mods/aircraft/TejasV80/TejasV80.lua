-- HAL Tejas Mk1, V80 local visual player test. Original project Lua (MIT).
-- Published airframe figures are cited in handoff/windows_runs/WINDOWS-017-first-flight/package/RECIPE.md.
-- SFM aerodynamic, fuel, handling and installed-thrust values below are
-- provisional test inputs, not measured Tejas data or a flight-fidelity claim.

TejasV80 = {
    Name = "TejasV80",
    -- Installed free/Community aircraft with a dynamic type use this sentinel
    -- for the top-level database identity as well as the shape/attribute ID.
    WorldID = WSTYPE_PLACEHOLDER,
    DisplayName = _("Tejas Astra V80"),
    Rate = 20, -- Provisional multiplayer reward value; free TF-51D uses 20.
    Shape = "Tejas-Mk1",
    shape_table_data = {
        {
            file = "Tejas-Mk1",
            name = "TejasV80",
            username = "TejasV80",
            index = WSTYPE_PLACEHOLDER,
            -- The installed TF-51D, Hawk, Su-34 and A-4E primary shape entries
            -- carry these registration fields. Numeric effects are provisional;
            -- no destroyed model or copied stock shape is referenced.
            life = 16,
            vis = 3,
            fire = {300, 2},
            classname = "lLandPlane",
            positioning = "BYNORMAL",
        },
    },
    -- Provisional Mission Editor jet-fighter map symbol mapping, as used by
    -- installed Hawk and A-4E definitions; no stock artwork is copied.
    mapclasskey = "P0091000025",
    -- Country availability for the first-flight editor probe. The exact
    -- string is present in installed A-4E and MiG-21 aircraft definitions.
    Countries = {"India"},
    -- Installed A-4E and T-45 community aircraft use this Mission Editor
    -- airplane category. It is a discovery probe, not a systems claim.
    Categories = {"{78EFB7A2-FD52-4b57-A6A6-3BF0E1D6555F}", "Interceptor"},
    -- Aircraft registrations in installed examples carry a fifth role label;
    -- the four-index prefix alone appears in weapon/loadout attributes.
    attribute = { wsType_Air, wsType_Airplane, wsType_Fighter, WSTYPE_PLACEHOLDER, "Fighters" },

    -- ADA 2015 Mk1 fighter; DRDO 2011 supplies wing area. Metres, square metres.
    length = 13.20,
    wing_span = 8.20,
    height = 4.40,
    wing_area = 38.4,
    -- ADA Mk1 empty/clean and archived HAL production maximum, kilograms.
    M_empty = 6560,
    M_nominal = 9800, -- ADA's operational clean takeoff, used provisionally as nominal.
    M_max = 13500,
    M_fuel_max = 2400, -- Provisional capacity for the prototype; source unknown.
    engines_count = 1, -- F404-GE-IN20 identified by GE and ADA.
    crew_size = 1,
    has_afteburner = true,
    has_speedbrake = true,

    -- Frame-1 V80 wheel mesh centres (datum lowered 1 m) converted from Blender (x,y,z) to
    -- DCS (x,z,-y). These describe the saved model, not certified gear data.
    nose_gear_pos = {2.725, -0.8125, 0.000},
    main_gear_pos = {-1.646, -0.6524, 1.158},
    nose_gear_wheel_diameter = 0.375,
    main_gear_wheel_diameter = 0.6952,
    -- Provisional suspension travel for a ground-spawn probe; revise only
    -- against observed DCS contact/taxi behaviour.
    nose_gear_amortizer_direct_stroke = 0.0,
    nose_gear_amortizer_reversal_stroke = -0.10,
    nose_gear_amortizer_normal_weight_stroke = -0.04,
    main_gear_amortizer_direct_stroke = 0.0,
    main_gear_amortizer_reversal_stroke = -0.12,
    main_gear_amortizer_normal_weight_stroke = -0.05,

    -- AI-facing thrust fields are kgf approximations of the provisional SFM
    -- sea-level row, not measured installed F404 thrust.
    thrust_sum_max = 5300,
    thrust_sum_ab = 8160,

    -- Provisional Mission Editor/AI planning parameters; no Tejas performance
    -- validation. These do not specify the player flight model's behaviour.
    H_max = 14000,
    V_opt = 220,
    V_take_off = 75,
    V_land = 65,
    V_max_sea_level = 350,
    V_max_h = 450,
    Vy_max = 180,
    Mach_max = 1.6,
    Ny_min = -3.0,
    Ny_max = 7.0,
    Ny_max_e = 7.0,
    AOA_take_off = 0.17,
    bank_angle_max = 85,
    average_fuel_consumption = 0.6,

    -- Explicit empty station table, as on the installed unarmed TF-51D.
    -- No Tejas connector or loadout is invented for this prototype.
    Pylons = {},
    -- No verified Tejas damage-cell map exists. Supply an empty collection
    -- for the DCS database scan without inventing damage identifiers.
    Damage = {},
    -- Every inspected installed free/AI fixed-wing aircraft exposes these
    -- collections. Empty values are registration scaffolding only; live
    -- crew, effects, sensor and light behavior still needs DCS evidence.
    engines_nozzles = {},
    crew_members = {
        [1] = {
            pos = {2.875, 1.510, 0.0}, -- Provisional visual anchor 18 cm below the V80 eye.
            can_be_playable = true,
            role = "pilot",
            role_display_name = _("Pilot"),
        },
    },
    fires_pos = {},
    Sensors = {},
    DamageParts = {},
    lights_data = { typename = "collection", lights = {} },
    -- Editor metadata only. Both test missions select Nothing.
    Tasks = { aircraft_task(Transport) },
    DefaultTask = aircraft_task(Nothing),
    net_animation = {
        0, 3, 5, -- Nose, right and left. Zero stowed and one down.
        11, 12, 15, 16, 17, -- Visual surfaces driven by the cockpit.
        21, 38, -- Air brakes and canopy.
    },

    -- Installed ED Hawk/Su-34 Lua establishes this eight-column aero table and
    -- three-column engine table schema. Every coefficient and Mach schedule is
    -- a provisional test value, chosen for a non-degenerate first-flight probe.
    SFM_Data = {
        aerodynamics = {
            Cy0 = 0.0,
            Mzalfa = 8.0,
            Mzalfadt = 1.25,
            kjx = 7.5,
            kjz = 0.00125,
            Czbe = -0.016,
            cx_gear = 0.06,
            cx_flap = 0.0, -- No trailing-edge flap is asserted for Tejas.
            cy_flap = 0.0,
            cx_brk = 0.08,
            table_data = {
                -- Mach, Cx0, Cya, B, B4, Omxmax, Aldop, Cymax
                {0.00, 0.024, 0.080, 0.12, 0.025, 1.0, 24, 1.25},
                {0.30, 0.023, 0.080, 0.12, 0.025, 2.0, 24, 1.25},
                {0.60, 0.025, 0.078, 0.12, 0.030, 3.0, 22, 1.15},
                {0.85, 0.032, 0.073, 0.15, 0.040, 3.0, 19, 1.00},
                {1.00, 0.052, 0.068, 0.22, 0.080, 2.8, 16, 0.88},
                {1.30, 0.047, 0.058, 0.24, 0.090, 2.2, 14, 0.78},
                {2.00, 0.050, 0.045, 0.25, 0.100, 1.0, 10, 0.60},
            },
        },
        engine = {
            Nmg = 65,
            MinRUD = 0,
            MaxRUD = 1,
            MaksRUD = 0.80,
            ForsRUD = 0.88,
            type = "TurboJet",
            hMaxEng = 15,
            dcx_eng = 0.010,
            cemax = 0.90,
            cefor = 1.80,
            dpdh_m = 5000,
            dpdh_f = 8000,
            table_data = {
                -- Mach, dry thrust N, afterburning thrust N.
                -- GE's >85 kN uninstalled rating is context, not a DCS deck.
                {0.00, 52000, 80000},
                {0.40, 50000, 78000},
                {0.80, 44000, 70000},
                {1.20, 35000, 57000},
                {1.60, 25000, 42000},
                {2.00, 16000, 30000},
            },
        },
    },
}

add_aircraft(TejasV80)
