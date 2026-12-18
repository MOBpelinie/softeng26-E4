-- Logical PostgreSQL data snapshot (layered)
BEGIN;

-- Table: locations (1 rows)
INSERT INTO locations (location_id, city_name, country, latitude, longitude) VALUES ('b099b3c9-195f-41ef-8d35-cdaebc88cae2', 'Athens', 'Greece', 37.9838, 23.7278);

-- Table: solar_systems (2 rows)
INSERT INTO solar_systems (system_id, location_id, name, peak_power_kwp, tilt_angle, azimuth_angle, system_loss_pct, is_saved, created_at) VALUES ('5874de8c-554f-4bbe-ade8-6350be885c11', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', 'Athens Roof', 5.0, 30.0, 0.0, 14.0, TRUE, '2026-12-18 19:15:34.616887+00:00');
INSERT INTO solar_systems (system_id, location_id, name, peak_power_kwp, tilt_angle, azimuth_angle, system_loss_pct, is_saved, created_at) VALUES ('42d5c765-e543-431b-9dd8-33f88c13cd30', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', 'Simulation Athens', 5.0, 30.0, 0.0, 14.0, FALSE, '2026-12-18 19:16:38.405772+00:00');

-- Table: yield_simulations (1 rows)
INSERT INTO yield_simulations (simulation_id, system_id, annual_kwh, monthly_kwh_json, avg_daily_irradiation, adjusted_7day_kwh, simulated_at) VALUES ('a70e47dd-ea1a-468a-aa50-42a790b1b02f', '42d5c765-e543-431b-9dd8-33f88c13cd30', 7866.7, '{''1'': 465.06, ''2'': 484.74, ''3'': 668.87, ''4'': 735.68, ''5'': 781.51, ''6'': 789.27, ''7'': 854.57, ''8'': 847.81, ''9'': 716.32, ''10'': 617.45, ''11'': 480.54, ''12'': 424.87}', 5.57, 56.02, '2026-12-18 19:16:38.420049+00:00');

-- Table: weather_forecasts (7 rows)
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('1876f0c5-6577-4ea1-9525-1e9d272c693c', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-18', 67.0, 5.5, 2.18, 3);
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('6963024f-585f-444d-b3e3-16b327691d36', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-19', 81.0, 7.3, 2.04, 3);
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('d3869218-e23b-4e19-b662-3a803b58d0e4', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-20', 74.0, 11.8, 2.39, 45);
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('c2291aaf-980c-4e43-8127-a858a165b8ef', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-21', 81.0, 20.0, 2.16, 63);
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('fb42305e-b895-4135-aa06-328bb0cbf65d', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-22', 67.0, 22.7, 2.64, 80);
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('2cb3fbaa-69f9-4204-aff6-f28fbb947275', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-23', 100.0, 6.1, 0.97, 80);
INSERT INTO weather_forecasts (forecast_id, location_id, forecast_date, cloud_cover_pct, wind_speed_kmh, shortwave_radiation, weather_code) VALUES ('5c034a7a-75cc-478d-975a-b141eb492346', 'b099b3c9-195f-41ef-8d35-cdaebc88cae2', '2026-12-24', 100.0, 11.0, 0.65, 80);

-- Table: weather_alerts (2 rows)
INSERT INTO weather_alerts (alert_id, system_id, severity, alert_type, message, triggered_at, is_active) VALUES ('a379b87a-0b83-405f-aad5-79443ac09a56', '5874de8c-554f-4bbe-ade8-6350be885c11', 'medium', 'HEAVY_CLOUD', 'Heavy cloud cover on 2026-12-23: 100.0%.', '2026-12-18 19:16:37.416761+00:00', TRUE);
INSERT INTO weather_alerts (alert_id, system_id, severity, alert_type, message, triggered_at, is_active) VALUES ('4ae634fe-b9f8-48a7-828a-35c873ab0ba5', '5874de8c-554f-4bbe-ade8-6350be885c11', 'medium', 'HEAVY_CLOUD', 'Heavy cloud cover on 2026-12-24: 100.0%.', '2026-12-18 19:16:37.416767+00:00', TRUE);

-- Table: scenario_comparisons (0 rows)

COMMIT;