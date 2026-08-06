%global debug_package %{nil}
%global user postgres
%global group postgres

Name: postgres_exporter
Version: 0.20.1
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
* Thu Aug 06 2026 Ivan Garcia <igarcia@cloudox.org> - 0.20.1
- [BUGFIX] stat_replication: fix "slot_name does not exist" by joining pg_replication_slots
* Thu Apr 23 2026 Ivan Garcia <igarcia@cloudox.org> - 0.19.1
- Initial packaging for the 0.19.1 branch
