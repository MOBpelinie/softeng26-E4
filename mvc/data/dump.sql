--
-- PostgreSQL database dump
--

\restrict WOmUrAzskFzfbvJNDzjgnO7mzHgt4G3v724O47An3csNbkbAomarhPQDXXchpin

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

ALTER TABLE IF EXISTS ONLY public.yield_simulations DROP CONSTRAINT IF EXISTS yield_simulations_system_id_fkey;
ALTER TABLE IF EXISTS ONLY public.weather_alerts DROP CONSTRAINT IF EXISTS weather_alerts_system_id_fkey;
ALTER TABLE IF EXISTS ONLY public.solar_systems DROP CONSTRAINT IF EXISTS solar_systems_location_id_fkey;
ALTER TABLE IF EXISTS ONLY public.scenario_comparisons DROP CONSTRAINT IF EXISTS scenario_comparisons_simulation_b_id_fkey;
ALTER TABLE IF EXISTS ONLY public.scenario_comparisons DROP CONSTRAINT IF EXISTS scenario_comparisons_simulation_a_id_fkey;
ALTER TABLE IF EXISTS ONLY public.yield_simulations DROP CONSTRAINT IF EXISTS yield_simulations_pkey;
ALTER TABLE IF EXISTS ONLY public.weather_alerts DROP CONSTRAINT IF EXISTS weather_alerts_pkey;
ALTER TABLE IF EXISTS ONLY public.solar_systems DROP CONSTRAINT IF EXISTS solar_systems_pkey;
ALTER TABLE IF EXISTS ONLY public.scenario_comparisons DROP CONSTRAINT IF EXISTS scenario_comparisons_pkey;
ALTER TABLE IF EXISTS ONLY public.locations DROP CONSTRAINT IF EXISTS locations_pkey;
DROP TABLE IF EXISTS public.yield_simulations;
DROP TABLE IF EXISTS public.weather_alerts;
DROP TABLE IF EXISTS public.solar_systems;
DROP TABLE IF EXISTS public.scenario_comparisons;
DROP TABLE IF EXISTS public.locations;
SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: locations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.locations (
    location_id uuid NOT NULL,
    city_name character varying(120),
    country character varying(120),
    latitude double precision NOT NULL,
    longitude double precision NOT NULL,
    created_at timestamp with time zone NOT NULL
);


ALTER TABLE public.locations OWNER TO postgres;

--
-- Name: scenario_comparisons; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.scenario_comparisons (
    comparison_id uuid NOT NULL,
    simulation_a_id uuid NOT NULL,
    simulation_b_id uuid NOT NULL,
    tariff_eur_kwh double precision NOT NULL,
    annual_kwh_diff double precision NOT NULL,
    annual_pct_diff double precision NOT NULL,
    annual_savings_diff_eur double precision NOT NULL,
    recommended_scenario character varying(10) NOT NULL,
    created_at timestamp with time zone NOT NULL
);


ALTER TABLE public.scenario_comparisons OWNER TO postgres;

--
-- Name: solar_systems; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.solar_systems (
    system_id uuid NOT NULL,
    location_id uuid NOT NULL,
    name character varying(120) NOT NULL,
    peak_power_kwp double precision NOT NULL,
    tilt_angle double precision NOT NULL,
    azimuth_angle double precision NOT NULL,
    system_loss_pct double precision NOT NULL,
    is_saved boolean NOT NULL,
    created_at timestamp with time zone NOT NULL
);


ALTER TABLE public.solar_systems OWNER TO postgres;

--
-- Name: weather_alerts; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.weather_alerts (
    alert_id uuid NOT NULL,
    system_id uuid NOT NULL,
    severity character varying(20) NOT NULL,
    alert_type character varying(50) NOT NULL,
    message text NOT NULL,
    triggered_at timestamp with time zone NOT NULL,
    is_active boolean NOT NULL
);


ALTER TABLE public.weather_alerts OWNER TO postgres;

--
-- Name: yield_simulations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.yield_simulations (
    simulation_id uuid NOT NULL,
    system_id uuid NOT NULL,
    annual_kwh double precision NOT NULL,
    monthly_kwh json NOT NULL,
    avg_daily_irradiation double precision NOT NULL,
    adjusted_7day_kwh double precision NOT NULL,
    forecast json NOT NULL,
    simulated_at timestamp with time zone NOT NULL
);


ALTER TABLE public.yield_simulations OWNER TO postgres;

--
-- Data for Name: locations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.locations (location_id, city_name, country, latitude, longitude, created_at) FROM stdin;
ca3c895b-46a3-4403-b7a0-fc7b22107186	Athens	Greece	37.98376	23.72784	2026-12-18 21:15:09.406394+02
c5f8ffea-9284-4e1e-a373-7243aed7db86	Bucharest	Romania	44.43225	26.10626	2026-12-18 21:20:55.865022+02
\.


--
-- Data for Name: scenario_comparisons; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.scenario_comparisons (comparison_id, simulation_a_id, simulation_b_id, tariff_eur_kwh, annual_kwh_diff, annual_pct_diff, annual_savings_diff_eur, recommended_scenario, created_at) FROM stdin;
\.


--
-- Data for Name: solar_systems; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.solar_systems (system_id, location_id, name, peak_power_kwp, tilt_angle, azimuth_angle, system_loss_pct, is_saved, created_at) FROM stdin;
586a6fb6-e20a-407b-b7e4-f49c29c97472	ca3c895b-46a3-4403-b7a0-fc7b22107186	Athens Rooftop 5kWp	5	30	0	14	t	2026-12-18 21:15:09.414588+02
47345bf6-95a0-49cb-949f-2329bd3a1d09	c5f8ffea-9284-4e1e-a373-7243aed7db86	Bucharest Roof 6kWp	6	35	0	14	t	2026-12-18 21:20:55.869388+02
\.


--
-- Data for Name: weather_alerts; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.weather_alerts (alert_id, system_id, severity, alert_type, message, triggered_at, is_active) FROM stdin;
\.


--
-- Data for Name: yield_simulations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.yield_simulations (simulation_id, system_id, annual_kwh, monthly_kwh, avg_daily_irradiation, adjusted_7day_kwh, forecast, simulated_at) FROM stdin;
8fe97996-4683-42d3-b0f7-771a8a75214e	586a6fb6-e20a-407b-b7e4-f49c29c97472	8047.44	{"Jan": 479.2, "Feb": 507.9, "Mar": 695.13, "Apr": 755.35, "May": 793.25, "Jun": 805.58, "Jul": 859.07, "Aug": 854.8, "Sep": 730.51, "Oct": 624.4, "Nov": 503.6, "Dec": 438.64}	5.7	56.03	[{"forecast_date": "2026-12-18", "cloud_cover_pct": 67.0, "wind_speed_kmh": 5.5, "shortwave_radiation": 7.86, "weather_code": 3, "estimated_kwh": 9.39}, {"forecast_date": "2026-12-19", "cloud_cover_pct": 81.0, "wind_speed_kmh": 7.3, "shortwave_radiation": 7.35, "weather_code": 3, "estimated_kwh": 8.78}, {"forecast_date": "2026-12-20", "cloud_cover_pct": 74.0, "wind_speed_kmh": 11.8, "shortwave_radiation": 8.61, "weather_code": 45, "estimated_kwh": 10.28}, {"forecast_date": "2026-12-21", "cloud_cover_pct": 81.0, "wind_speed_kmh": 20.0, "shortwave_radiation": 7.76, "weather_code": 63, "estimated_kwh": 9.27}, {"forecast_date": "2026-12-22", "cloud_cover_pct": 67.0, "wind_speed_kmh": 22.7, "shortwave_radiation": 9.51, "weather_code": 80, "estimated_kwh": 11.36}, {"forecast_date": "2026-12-23", "cloud_cover_pct": 100.0, "wind_speed_kmh": 6.1, "shortwave_radiation": 3.48, "weather_code": 80, "estimated_kwh": 4.16}, {"forecast_date": "2026-12-24", "cloud_cover_pct": 100.0, "wind_speed_kmh": 11.0, "shortwave_radiation": 2.34, "weather_code": 80, "estimated_kwh": 2.79}]	2026-12-18 21:15:12.244306+02
\.


--
-- Name: locations locations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.locations
    ADD CONSTRAINT locations_pkey PRIMARY KEY (location_id);


--
-- Name: scenario_comparisons scenario_comparisons_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.scenario_comparisons
    ADD CONSTRAINT scenario_comparisons_pkey PRIMARY KEY (comparison_id);


--
-- Name: solar_systems solar_systems_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.solar_systems
    ADD CONSTRAINT solar_systems_pkey PRIMARY KEY (system_id);


--
-- Name: weather_alerts weather_alerts_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.weather_alerts
    ADD CONSTRAINT weather_alerts_pkey PRIMARY KEY (alert_id);


--
-- Name: yield_simulations yield_simulations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.yield_simulations
    ADD CONSTRAINT yield_simulations_pkey PRIMARY KEY (simulation_id);


--
-- Name: scenario_comparisons scenario_comparisons_simulation_a_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.scenario_comparisons
    ADD CONSTRAINT scenario_comparisons_simulation_a_id_fkey FOREIGN KEY (simulation_a_id) REFERENCES public.yield_simulations(simulation_id);


--
-- Name: scenario_comparisons scenario_comparisons_simulation_b_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.scenario_comparisons
    ADD CONSTRAINT scenario_comparisons_simulation_b_id_fkey FOREIGN KEY (simulation_b_id) REFERENCES public.yield_simulations(simulation_id);


--
-- Name: solar_systems solar_systems_location_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.solar_systems
    ADD CONSTRAINT solar_systems_location_id_fkey FOREIGN KEY (location_id) REFERENCES public.locations(location_id);


--
-- Name: weather_alerts weather_alerts_system_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.weather_alerts
    ADD CONSTRAINT weather_alerts_system_id_fkey FOREIGN KEY (system_id) REFERENCES public.solar_systems(system_id);


--
-- Name: yield_simulations yield_simulations_system_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.yield_simulations
    ADD CONSTRAINT yield_simulations_system_id_fkey FOREIGN KEY (system_id) REFERENCES public.solar_systems(system_id);


--
-- PostgreSQL database dump complete
--

\unrestrict WOmUrAzskFzfbvJNDzjgnO7mzHgt4G3v724O47An3csNbkbAomarhPQDXXchpin

