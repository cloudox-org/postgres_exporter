%global debug_package %{nil}
%global user postgres
%global group postgres

Name: postgres_exporter
Version: 0.21.1
Release: 1%{?dist}
Summary: Prometheus exporter for PostgreSQL server metrics
License: ASL 2.0
URL:     https://github.com/prometheus-community/postgres_exporter

Source0: https://github.com/prometheus-community/postgres_exporter/releases/download/v%{version}/%{name}-%{version}.linux-amd64.tar.gz
Source1: %{name}.unit
Source2: %{name}.default
Source3: https://raw.githubusercontent.com/prometheus-community/%{name}/v%{version}/queries.yaml

%{?systemd_requires}
Requires(pre): shadow-utils

%description
Prometheus exporter for PostgreSQL server metrics.

%prep
%setup -q -n %{name}-%{version}.linux-amd64

%build
/bin/true

%install
mkdir -vp %{buildroot}%{_sharedstatedir}/%{name}
install -D -m 755 %{name} %{buildroot}%{_bindir}/%{name}
install -D -m 644 %{SOURCE2} %{buildroot}%{_sysconfdir}/default/%{name}
install -D -m 644 %{SOURCE1} %{buildroot}%{_unitdir}/%{name}.service
install -D -m 644 %{SOURCE3} %{buildroot}%{_sysconfdir}/prometheus/%{name}_queries.yaml

%pre
getent group postgres >/dev/null || groupadd -r postgres
getent passwd postgres >/dev/null || \
useradd -r -g postgres -d %{_sharedstatedir}/%{name} -s /sbin/nologin -c "postgres_exporter service" postgres
exit 0

%post
%systemd_post %{name}.service

%preun
%systemd_preun %{name}.service

%postun
%systemd_postun %{name}.service

%files
%defattr(-,root,root,-)
%{_bindir}/%{name}
%config(noreplace) %{_sysconfdir}/default/%{name}
%dir %attr(755, %{user}, %{group}) %{_sharedstatedir}/%{name}
%{_unitdir}/%{name}.service
%config(noreplace) %{_sysconfdir}/prometheus/%{name}_queries.yaml

%changelog
* Sat Nov 28 2026 Ivan Garcia <igarcia@cloudox.org> - 0.21.1-1
- Update to 0.21.1
- Publish RPMs as GitHub release assets instead of copying them over SSH
- [CHANGE] Fix container image publishing #1469
- 0.21.0: WARNING: non-negative 64-bit counters are now wrapped at 2^53 by default;
  the first scrape after upgrade may show a one-time false rate spike.
  Use --no-wrap-large-counters to keep the previous behavior
- 0.21.0: DEPRECATION: DATA_SOURCE_URI, DATA_SOURCE_URI_FILE, DATA_SOURCE_USER_FILE,
  DATA_SOURCE_PASS_FILE and all PG_EXPORTER_* environment variables are deprecated
  in favor of flags and will be removed in v0.22.0
- [CHANGE] Add --datasource.* CLI flags and deprecate the DATA_SOURCE_* env vars they replace #1376
- [CHANGE] Wrap non-negative 64-bit counters at 2^53 to preserve single-unit precision #1351
- [CHANGE] Enforce concurrent scrape limits through --web.max-requests (default 40) #1428
- [CHANGE] stat_replication: Add pid label to disambiguate replication connections #1353
- [CHANGE] stat_activity_autovacuum: Add datname and schemaname labels #1419
- [CHANGE] Deprecate PG_EXPORTER_WEB_TELEMETRY_PATH; use --web.telemetry-path #1428
- [CHANGE] Deprecate the remaining PG_EXPORTER_* environment variables #1451
- [CHANGE] Drop all metrics from a collector that fails part way through a scrape #1401
- [CHANGE] Run database-scoped collectors against every configured/discovered database #1378
- [FEATURE] Add --web.disable-exporter-metrics #1428
- [FEATURE] Export pg_settings_pending_restart from the settings collector #1396
- [FEATURE] replication_slots: Export conflicting, inactive_since, failover and synced on PostgreSQL 17+ #1421
- [FEATURE] Reload the configuration file through POST /-/reload or SIGHUP #1406
- [FEATURE] Make the exporter embeddable as a Go library #1330
- [FEATURE] Add Amazon Aurora PostgreSQL collectors: aurora_replica_status, aurora_global_db_status,
  aurora_stat_logical_wal_cache, aurora_stat_database, aurora_global_db_instance_status,
  aurora_stat_get_db_commit_latency, aurora_stat_dml_activity, aurora_stat_bgwriter,
  aurora_stat_optimized_reads_cache, aurora_instance #1311 #1410 #1414 #1425 #1411 #1413 #1412 #1426 #1427 #1433
- [ENHANCEMENT] Allow running without a configuration file #1370
- [ENHANCEMENT] Update github.com/lib/pq to v1.12.3 (sslmode=prefer/allow, target_session_attrs) #1349
- [ENHANCEMENT] Include the LICENSE and NOTICE files in the container image #1380
- [BUGFIX] Add unit-correct pg_database_wraparound_age_datfrozenxid/datminmxid gauges #1417
- [BUGFIX] Fix long_running_transactions to count only transactions older than a threshold #1379
- [BUGFIX] Fix the wal collector on Amazon Aurora PostgreSQL without pg_ls_waldir() #1312
- [BUGFIX] Fix the replication collector failing on Amazon Aurora PostgreSQL #1424
- [BUGFIX] Fix key=value DSNs that contain = in a value #1423
- [BUGFIX] Redact passwords from logged connection errors #1409
- [BUGFIX] Redact secrets passed as query string parameters in logged DSNs #1389
- [BUGFIX] Apply --collection-timeout to the legacy exporter and custom queries #1393
- [BUGFIX] stat_activity_autovacuum: Skip workers whose xact_start is NULL #1381
- [BUGFIX] stat_database: Report errors raised while reading query results #1399
* Thu Aug 06 2026 Ivan Garcia <igarcia@cloudox.org> - 0.20.1-1
- [BUGFIX] stat_replication: fix "slot_name does not exist" by joining pg_replication_slots
* Thu Apr 23 2026 Ivan Garcia <igarcia@cloudox.org> - 0.19.1-1
- Initial packaging for the 0.19.1 branch
