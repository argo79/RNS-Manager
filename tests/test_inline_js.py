import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = [
    ROOT / 'manager/templates/monitor.html',
    ROOT / 'manager/templates/index.html',
    ROOT / 'messenger/templates/lxmf_chat.html',
]


@unittest.skipUnless(shutil.which('node'), 'node non disponibile')
class InlineJavascriptTests(unittest.TestCase):
    def test_inline_scripts_are_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            for template in TEMPLATES:
                source = template.read_text(encoding='utf-8')
                scripts = re.findall(r'<script(?![^>]*src=)[^>]*>(.*?)</script>', source, re.S)
                code = '\n;\n'.join(scripts).replace('{{ version }}', '1.0.0').replace('{{version}}', '1.0.0')
                target = Path(tmp) / (template.stem + '.js')
                target.write_text(code, encoding='utf-8')
                result = subprocess.run(['node', '--check', str(target)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, f'{template}: {result.stderr}')

    def test_no_unpinned_opus_cdn(self):
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertNotIn('opus-media-recorder@latest', source)
        self.assertNotIn('opus-media-recorder', source)

    def test_stats_identity_hash_is_full_and_clickable(self):
        source = (ROOT / 'manager/templates/monitor.html').read_text(encoding='utf-8')
        self.assertIn('class="stats-identity-hash"', source)
        self.assertIn("showIdentityInTab('${escapeJsString(fullHash)}')", source)
        self.assertNotIn('id.hash.slice(0,16)', source)
        self.assertNotIn('identity_hash).slice(0,16)', source)

    def test_messenger_assets_are_local_and_map_is_keyless(self):
        template = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        backend = (ROOT / 'messenger/lxmf_chat.py').read_text(encoding='utf-8')
        self.assertNotIn('cdn.socket.io', template)
        self.assertNotIn('unpkg.com/leaflet', template)
        self.assertIn('/static/vendor/socket.io/socket.io.min.js', template)
        self.assertIn('/static/vendor/leaflet/leaflet.js', template)
        self.assertNotIn('maps.google', template.lower())
        self.assertIn('World_Street_Map', template)
        self.assertNotIn('basemaps.cartocdn.com', template)
        self.assertIn('tile.openstreetmap.org', template)
        self.assertIn('opentopomap.org', template)
        self.assertIn('cyclosm.openstreetmap.fr', template)
        self.assertNotIn('cdn.socket.io', backend)
        self.assertNotIn('unpkg.com', backend)

    def test_messenger_map_fallbacks(self):
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('id="mapStatus"', source)
        self.assertIn('invalidateMapSize', source)
        self.assertIn('retryMap', source)
        self.assertIn('World_Street_Map', source)
        self.assertIn('World_Topo_Map', source)
        self.assertIn('World_Imagery', source)
        self.assertIn('mapLayerSelect', source)
        self.assertIn('tile.openstreetmap.org', source)
        self.assertIn('opentopomap.org', source)
        self.assertIn('cyclosm.openstreetmap.fr', source)
        self.assertIn('fitMapToMarkers', source)
        self.assertNotIn('basemaps.cartocdn.com', source)

    def test_messenger_announce_list_refresh(self):
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('applyAnnounceToPeerList', source)
        self.assertIn('startPeerRefreshWatchdog', source)
        self.assertIn('schedulePeerDisplay', source)
        self.assertIn('if (peerRefreshTimer) return;', source)
        self.assertNotIn('if (peerRefreshTimer) clearTimeout(peerRefreshTimer);', source)
        # Anti-flood: peer_update NON deve rifare il fetch completo della lista
        # a ogni annuncio; il watchdog resta come rete di sicurezza (15 s).
        self.assertNotIn('schedulePeerRefresh(800)', source)
        self.assertIn('schedulePeerRefresh(0);\n                }\n            }, 15000);', source)
        self.assertIn('/api/announce/stats', source)
        self.assertIn('announceStatsDisplay', source)
        self.assertIn('/api/telemetry/stats', source)
        self.assertIn('allowTelemetryRequests', source)
        self.assertIn('telemetryDiagnostics', source)
        # Il vecchio filtro "messaggi di servizio" e' stato rimosso: i comandi
        # ora finiscono nel log della finestra Telemetria.
        self.assertNotIn('isServiceMessage', source)
        self.assertNotIn('serviceFilterBtn', source)
        self.assertNotIn('rns_messenger_hide_service', source)
        self.assertIn('isCommandOrTelemetryMessage', source)
        self.assertIn('telemetryLog', source)
        self.assertIn('interface_types', source)
        self.assertIn('rnode-hash', source)
        self.assertIn('sendingInFlight', source)
        self.assertIn('MAX_MAP_PEERS = 2000', source)
        self.assertIn('updateMapMarkerCount', source)
        self.assertIn('interfaceFilterMarkerCount', source)
        self.assertIn('togglePeerCard', source)
        self.assertIn('peer-compact-meta', source)
        self.assertIn('peer-compact-hops', source)
        self.assertIn('peer-compact-age', source)
        self.assertIn('formatPeerAge', source)
        self.assertIn('updatePeerAgeLabels', source)
        self.assertNotIn('compactTypeLabel', source)
        self.assertIn('peer_hops_unknown', source)
        self.assertIn('peer.hops !== undefined && peer.hops !== null', source)
        self.assertIn('peer-card-head', source)
        self.assertIn('renderAspectMapMarkers', source)
        self.assertIn('aspectMarkersByHash', source)
        self.assertIn('announce_info', source)
        self.assertIn('/api/map/peers', source)
        self.assertNotIn('iface-map-name', source)
        self.assertIn('showContactMarkers', source)
        self.assertIn('peerAspectSelect', source)
        self.assertNotIn('announceAspects', source)
        self.assertIn('map-mode', source)
        self.assertIn('mapModeBtn', source)
        self.assertIn('mapLayerSelect', source)
        self.assertIn('fitMapToMarkers', source)
        self.assertIn('centerOnMe', source)
        self.assertIn('measureTool', source)
        self.assertIn('measureLayer', source)
        self.assertIn('mapMeasureTool', source)
        self.assertIn('clearMeasurements', source)
        self.assertIn('measureHoverLine', source)
        self.assertIn('clearMeasureHover', source)
        self.assertIn('updateMeasureHover', source)
        self.assertIn('measureDistanceTotal', source)
        self.assertIn('measureCircleMetrics', source)
        self.assertIn('measureRectangleMetrics', source)
        self.assertIn('telephonyCallBtn', source)
        self.assertIn('notificationStack', source)
        self.assertIn('callOverlay', source)
        self.assertIn('notifyMessage', source)
        self.assertIn('notifyIncomingCall', source)
        self.assertIn('updateCallOverlay', source)
        self.assertIn('markPeerRead', source)
        self.assertIn('showBrowserNotification', source)
        self.assertIn('playMessageSound', source)
        self.assertIn('startCallRingtone', source)
        self.assertIn('notificationSettings', source)
        self.assertIn('startTelephonyCall', source)
        self.assertIn('answerTelephonyCall', source)
        self.assertIn('hangupTelephonyCall', source)
        self.assertIn('telephony_audio_in', source)
        self.assertIn('playTelephonyPcm', source)
        self.assertIn('sidebarDestinationHash', source)
        self.assertNotIn('sidebarAspectName', source)
        self.assertNotIn('sidebarIdentityHash', source)
        self.assertIn('RNS Messenger', source)
        self.assertIn('updateAspectSidebar', source)
        self.assertIn('/api/aspect_hash', source)
        self.assertIn('supportsContactGroups', source)
        self.assertIn('loadTelephonyHistory', source)
        self.assertIn('renderTelephonyHistory', source)
        self.assertIn('telephonyHistory', source)
        self.assertIn('telephony_history_updated', source)
        self.assertIn('/api/telephony/history', source)
        self.assertIn('focusMap: true', source)
        self.assertIn('focusMap: false', source)
        self.assertIn('map.panTo', source)
        self.assertIn('loadReticulumInterfaces', source)
        self.assertIn('/api/reticulum/interfaces', source)
        self.assertIn('addInterfaceFromPopup', source)
        self.assertIn('interfaceConfigHtml', source)
        self.assertIn('INTERFACE_CONFIG_SCHEMAS', source)
        self.assertIn('disableReticulumInterfaceFromPopup', source)
        self.assertIn('spreading_factor', source)
        self.assertIn('coding_rate', source)
        self.assertIn('interface-config-btn', source)
        self.assertIn('openPeerChatFromMap', source)
        self.assertIn('showPeerPopupWithoutLocation', source)
        self.assertIn('peerPopupHtml(peer, null, hops)', source)
        self.assertIn('/api/raw/${data.hash}', source)
        self.assertIn('/api/raw/${msg.hash}', source)
        self.assertIn("mapEl.style.display = 'block'", source)
        self.assertIn('peerPopupHtml(peer, null, hops)', source)
        self.assertIn('requestTelemetryFromMap', source)
        self.assertIn('startCallFromMap', source)
        self.assertIn('requestLiveTelemetry(peer = currentPeer)', source)
        self.assertIn('startTelephonyCall(peer = currentPeer)', source)
        self.assertIn('setReticulumInterfaceEnabledFromPopup', source)
        self.assertIn('positionFilterControls', source)
        self.assertIn('currentPositionFilter', source)
        self.assertIn('peerHasLocation', source)
        self.assertIn('setPositionFilter', source)
        self.assertIn('openRnsStatus', source)
        self.assertIn('loadRnsStatus', source)
        self.assertIn('rnsStatusModal', source)
        handler_start = source.index('function handleNewMessage(')
        raw_start = source.index('if (msg.raw_hex)', handler_start)
        belongs_start = source.index('const belongs = messageBelongsToCurrentPeer(msg);', handler_start)
        self.assertLess(raw_start, belongs_start)
        # Recupero messaggi persi durante disconnessioni Socket.IO
        self.assertIn("socket.on('new_message', (msg) => handleNewMessage(msg));", source)
        self.assertIn('recoverPendingMessages', source)
        self.assertIn('/api/messages/pending', source)
        self.assertIn('/api/rns/status', source)
        self.assertIn('interface_config_on', source)
        self.assertIn('setReticulumInterfaceEnabledFromPopup', source)
        css = (ROOT / 'messenger/static/rns_lxmf.css').read_text(encoding='utf-8')
        self.assertIn('.position-filter-controls', css)
        self.assertIn('.rns-status-output', css)
        self.assertIn('left: 48px', css)
        # I menu a tendina (config + lingua) devono restare leggibili in dark
        self.assertIn('color-scheme: dark', css)
        self.assertIn('select option', css)
        self.assertIn('marker-action-row', source)
        self.assertIn('marker-action-btn', source)
        self.assertIn('data-peer-hash', source)
        self.assertIn('scrollSelectedPeerIntoView', source)
        self.assertIn("localType: 'BackboneClientInterface'", source)
        self.assertIn("localType: 'TCPClientInterface'", source)
        self.assertIn('selectedInterfaceTypes', source)
        self.assertIn('interfaceFilterPanel', source)
        self.assertIn('interface-filter-chip', source)
        self.assertIn('iface-map-marker', source)
        self.assertIn('setPropagationNode', source)
        self.assertIn('setPropagationFromPeer', source)
        self.assertIn('propagationStatus', source)
        self.assertIn('peerGroupControls', source)
        self.assertIn('messageComposer', source)
        self.assertNotIn('peer-readonly-note', source)
        self.assertNotIn('Aspect informativo:', source)
        self.assertIn('toggleRawEntry', source)
        self.assertIn('clearMessages', source)
        self.assertIn('message_rangetest_title', source)
        self.assertIn('message_rangetest_stop_title', source)
        self.assertIn('historyFrom', source)
        self.assertIn('historyTo', source)
        self.assertIn('setHistoryPreset', source)
        self.assertIn('historyOlderPage', source)
        self.assertIn('historyNewerPage', source)
        self.assertIn('HISTORY_PAGE_SIZE', source)
        self.assertIn('raw-entry-details', source)

    def test_messenger_flood_throttling(self):
        # Un flood di messaggi/telemetria non deve bloccare il thread UI:
        # render mappa de-bounced e entry RAW accorpate in batch.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('scheduleMapUpdate', source)
        self.assertIn('flushRawEntries', source)
        self.assertIn('pendingRawEntries', source)
        # Il telemetry dashboard non deve piu' ri-renderizzare la mappa in sincrono
        self.assertNotIn("""                    if (selected) {
                        renderAspectMapMarkers();
                        focusPeerOnMap(selected);""", source)

    def test_messenger_large_conversation_paging(self):
        # Conversazioni grandi: rendering a blocchi da 50 messaggi con pulsante
        # "carica precedenti"; storico telemetria con "carica altri" incrementale
        # (vedi tutto) e marker mappa limitati.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('const CHAT_PAGE_SIZE = 50;', source)
        self.assertIn('chatRenderLimit', source)
        self.assertIn('loadOlderMessages', source)
        self.assertIn('loadMoreTelemetryHistory', source)
        self.assertIn('historyAll', source)
        self.assertIn('historyMoreRowHtml', source)
        self.assertIn('HISTORY_MAP_MAX', source)
        self.assertIn('loading="lazy"', source)

    def test_messenger_webkit_map_stability(self):
        # WebKitGTK su NVIDIA: animazioni Leaflet disattivate e mappa dello
        # storico aggiornata in append (solo i nuovi marker) per ridurre il
        # carico di rendering e il rischio di crash del WebProcess.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('zoomAnimation: false', source)
        self.assertIn('fadeAnimation: false', source)
        self.assertIn('markerZoomAnimation: false', source)
        self.assertIn('map.panTo(target, { animate: false });', source)
        self.assertIn('options.append === true', source)
        self.assertIn('showHistoryOnMap(fresh, { append: true })', source)

    def test_messenger_conversation_refresh_merges_status(self):
        # Il polling periodico di /api/conversation deve aggiornare lo stato
        # (delivered/failed) anche dei messaggi gia' in memoria, cosi' una
        # delivery_update persa non lascia il messaggio bloccato su "sent".
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn("msg.status === 'delivered' || msg.status === 'failed'", source)
        self.assertIn('existing.status = msg.status', source)
        self.assertIn('existing.delivered_at = msg.delivered_at', source)

    def test_messenger_notification_permission_ux(self):
        # Spuntando "Notifiche browser" senza permesso si chiede il permesso;
        # il pulsante "Abilita notifiche" riflette lo stato.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn("Notification.permission !== 'granted'", source)
        self.assertIn('notificationSettings.desktop = desktopEl.checked', source)
        self.assertIn('permBtn.style.display', source)

    def test_messenger_unread_panel_and_global_note(self):
        # La campanella apre i messaggi non letti (non le impostazioni) e il
        # config avverte che le spunte globali annullano i pulsanti per-contatto.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('unreadPanel', source)
        self.assertIn('toggleUnreadPanel', source)
        self.assertIn('renderUnreadPanel', source)
        self.assertIn('openUnreadPeer', source)
        self.assertIn('openNotificationSettingsFromPanel', source)
        self.assertIn('globalPermissionNote', source)

    def test_messenger_peer_permission_ui(self):
        # Icone compatte, filtro permessi e riprova su failed.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('permissionFilterControls', source)
        self.assertIn('matchesPermissionFilter', source)
        self.assertIn('setPermissionFilter', source)
        self.assertIn('peer-perm-mini', source)
        self.assertIn('function retryMessage', source)
        self.assertIn('/api/message/retry', source)
        self.assertIn('transferSummary', source)

    def test_messenger_peer_permission_toggles(self):
        # Pulsanti per contatto per concedere telemetria/comandi al peer.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('togglePeerPermission', source)
        self.assertIn("'allow_telemetry'", source)
        self.assertIn("'allow_commands'", source)
        self.assertIn('/api/peer/update', source)

    def test_messenger_uptime_humanized(self):
        # L'uptime della telemetria ricevuta ("Uptime: 65762s") va mostrato
        # in giorni/ore/minuti/secondi invece che in secondi grezzi.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('function formatUptimeText', source)
        self.assertIn('formatUptimeText(telemetryData.information.contents)', source)

    def test_messenger_audio_metadata(self):
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('data.audio_mode', source)
        self.assertIn('audio_size', source)
        self.assertNotIn("attachments[0].mode = 16", source)

    def test_command_or_telemetry_message_keeps_messages_with_content(self):
        # Un messaggio con testo o allegati è un messaggio reale anche se
        # contiene telemetria (es. il primo messaggio dopo un riavvio): va
        # mostrato in chat, non nel log comandi/telemetria.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        match = re.search(r'function isCommandOrTelemetryMessage\(msg\) \{.*?\n        \}', source, re.S)
        self.assertIsNotNone(match, 'isCommandOrTelemetryMessage non trovata')
        script = match.group(0) + """
const assert = require('assert');
assert.strictEqual(isCommandOrTelemetryMessage({ content: 'Certo che ti ricevo!', telemetry_data: { battery: {} } }), false);
assert.strictEqual(isCommandOrTelemetryMessage({ content: '', telemetry_data: { battery: {} } }), true);
assert.strictEqual(isCommandOrTelemetryMessage({ content: 'img', attachments: [{ type: 'image' }], telemetry_data: { x: 1 } }), false);
assert.strictEqual(isCommandOrTelemetryMessage({ title: 'Command', content: '', telemetry_data: { x: 1 } }), true);
assert.strictEqual(isCommandOrTelemetryMessage({ title: 'Telemetry Request', content: '' }), true);
assert.strictEqual(isCommandOrTelemetryMessage({ content: 'ciao' }), false);
console.log('OK');
"""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'is_service_message.js'
            target.write_text(script, encoding='utf-8')
            result = subprocess.run(['node', str(target)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('OK', result.stdout)

    def test_messenger_attachment_download_original_name(self):
        # Immagini/audio/file scaricabili col nome originale; ?download=1 forza
        # la disposizione attachment lato backend.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn("const dlUrl = `/api/attachment/${msg.hash}?download=1`;", source)
        self.assertIn("const imgName = attData.name || `image.${attData.format || 'jpg'}`;", source)
        self.assertIn('download="${escapeHtml(imgName)}"', source)
        self.assertIn('title="Salva"', source)
        backend = (ROOT / 'messenger/lxmf_chat.py').read_text(encoding='utf-8')
        self.assertIn("force_download = str(request.args.get('download')", backend)
        self.assertIn("name_hint = att.get('name')", backend)

    def test_messenger_mic_permission_patch(self):
        # La finestra nativa WebKitGTK deve autorizzare il microfono (getUserMedia)
        # collegando il segnale permission-request prima di avviare la finestra.
        backend = (ROOT / 'messenger/lxmf_chat.py').read_text(encoding='utf-8')
        self.assertIn('def _enable_webkit_media_permissions()', backend)
        self.assertIn("self.webview.connect('permission-request'", backend)
        self.assertIn('request.allow()', backend)

    def test_messenger_image_preview_and_retry_formats(self):
        # Anteprima per piu' formati (bmp/ico/avif) con fallback, SVG solo
        # download, e retry che preserva il formato immagine.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('attachmentPreviewFallback', source)
        self.assertIn("const nonPreviewable = ['svg', 'heic', 'heif', 'tif', 'tiff'].includes(imgFormat);", source)
        backend = (ROOT / 'messenger/lxmf_chat.py').read_text(encoding='utf-8')
        self.assertIn('IMAGE_INLINE_FORMATS', backend)
        self.assertIn('detect_image_format(file_bytes)', backend)
        core = (ROOT / 'messenger/messenger.py').read_text(encoding='utf-8')
        self.assertIn('def detect_image_format(data):', core)
        self.assertIn('image_type=image_type,', core)

    def test_info_modal_replace_footer(self):
        # I crediti/versione/donazioni non stanno piu' in un footer sempre
        # visibile: c'e' un pulsante info nell'header che apre una modale.
        templates = {
            'manager/templates/index.html': 'id="info-modal"',
            'manager/templates/monitor.html': 'id="info-modal"',
            'messenger/templates/lxmf_chat.html': 'id="infoModal"',
        }
        for rel, modal_marker in templates.items():
            source = (ROOT / rel).read_text(encoding='utf-8')
            self.assertNotIn('<footer', source, rel)
            self.assertNotIn('appFooter', source, rel)
            self.assertIn('openInfoModal', source, rel)
            self.assertIn('copyInfoAddress', source, rel)
            self.assertIn(modal_marker, source, rel)
            self.assertIn('about_info_title', source, rel)
            self.assertIn('v{{ version }}', source, rel)
            self.assertIn('{{ email }}', source, rel)
            self.assertIn("donations.get('XRP'", source, rel)
            # Stato aggiornamenti reattivo alla lingua (niente testo fisso)
            self.assertIn('function renderUpdateStatus', source, rel)
            self.assertIn('lastUpdateResult = data', source, rel)
            self.assertIn('renderUpdateStatus();', source, rel)
        # Cache-busting del JSON traduzioni nel Manager
        index_source = (ROOT / 'manager/templates/index.html').read_text(encoding='utf-8')
        self.assertIn('index_translations.json?v={{ version }}', index_source)


    def test_raw_packets_are_deduplicated(self):
        # Lo stesso pacchetto puo' arrivare via socket e dalla coda di
        # recupero (/api/messages/pending): la lista PACCHETTI deve
        # deduplicare per hash per non mostrarlo due volte.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('entry.dataset.hash = msgHash;', source)
        self.assertIn('child.dataset.hash === msgHash', source)

    def test_monitor_panels_collapsible(self):
        # Le tre finestre del monitor (telemetria, mappa, pacchetti) devono
        # ridursi a una barra header e riaprirsi al click; di default la
        # finestra in basso e' collassata e la mappa occupa piu' spazio.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        for panel in ('telemetry', 'map', 'bottom'):
            self.assertIn(f"toggleMonitorPanel('{panel}')", source)
        self.assertIn('function toggleMonitorPanel(', source)
        self.assertIn('function initMonitorPanels(', source)
        self.assertIn("MONITOR_PANEL_STORAGE_KEY = 'rns_messenger_monitor_panels'", source)
        self.assertIn('const defaults = { telemetry: false, map: false, bottom: true };', source)
        self.assertIn('initMonitorPanels();', source)
        css = (ROOT / 'messenger/static/rns_lxmf.css').read_text(encoding='utf-8')
        self.assertIn('.monitor-panel-header', css)
        self.assertIn('.panel-collapsed', css)
        self.assertIn('.telemetry-panel-body', css)
        self.assertIn('.telemetry-map-body', css)
        self.assertIn('.telemetry-bottom-body', css)
        # Struttura piatta: telemetria/mappa/pacchetti sono figlie dirette
        # del container (niente wrapper top-section), cosi' collassandole
        # lo spazio viene riassegnato e la sezione in basso risale.
        self.assertNotIn('telemetry-top-section', source)
        self.assertNotIn('telemetry-top-section', css)
        self.assertIn('padding: 5px;', css)
        self.assertIn('gap: 5px;', css)

    def test_appearance_color_picker(self):
        # Il config deve offrire palette + selettore nativo + campo hex
        # sincronizzati per i colori dell'icona peer (foreground/sfondo).
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('id="appearanceFgColor"', source)
        self.assertIn('id="appearanceBgColor"', source)
        self.assertIn('type="color"', source)
        self.assertIn('APPEARANCE_PALETTE', source)
        self.assertIn('function setAppearanceColor(', source)
        self.assertIn('function initColorPickers(', source)
        self.assertIn('initColorPickers();', source)
        self.assertIn('class="color-swatches" data-color-target="fg"', source)
        self.assertIn('class="color-swatches" data-color-target="bg"', source)
        css = (ROOT / 'messenger/static/rns_lxmf.css').read_text(encoding='utf-8')
        self.assertIn('.color-picker-row', css)
        self.assertIn('.color-swatch', css)
        self.assertIn('.color-native', css)


    def test_save_config_includes_appearance(self):
        # Il bottone "SALVA" (saveConfig) deve persistere anche l'appearance
        # (icona + colori), non solo delivery/stamp/audio/checkbox.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        start = source.index('async function saveConfig()')
        end = source.index('async function', start + 10)
        block = source[start:end]
        self.assertIn('appearance: [', block)
        self.assertIn("document.getElementById('appearanceIcon').value", block)

    def test_mdi_icons_vendored_offline(self):
        # Il font MDI non deve piu' dipendere dalla CDN: subset locale con le
        # sole icone usate, cosi' i marker funzionano offline.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertNotIn('cdn.jsdelivr.net/npm/@mdi/font', source)
        self.assertIn('/static/vendor/mdi/mdi-subset.css', source)
        vendor = ROOT / 'messenger/static/vendor/mdi'
        self.assertTrue((vendor / 'mdi-subset.css').is_file())
        self.assertTrue((vendor / 'mdi-subset.woff2').is_file())
        css = (vendor / 'mdi-subset.css').read_text(encoding='utf-8')
        self.assertIn('@font-face', css)
        self.assertIn('mdi-subset.woff2', css)
        for name in ('antenna', 'map-marker', 'robot', 'account-outline'):
            self.assertIn('.mdi-%s' % name, css)


    def test_command_log_and_chat_menu(self):
        # I comandi/telemetria vanno nel log della finestra Telemetria (non in
        # chat), i pacchetti restano in PACCHETTI. Le azioni stanno nel menu
        # "tre puntini" della chat, con Pulisci per singolo pannello.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        for fn in ('isCommandOrTelemetryMessage', 'buildCommandBoxHtml',
                   'telemetryLogEntryHtml', 'renderTelemetryLog',
                   'addTelemetryLogEntry', 'clearTelemetryPanel', 'clearMapPanel',
                   'toggleChatActionsMenu'):
            self.assertIn('function ' + fn + '(', source, fn)
        self.assertIn('let telemetryLog = [];', source)
        self.assertIn('id="telemetryLogList"', source)
        self.assertIn('addTelemetryLogEntry(msg);', source)
        # niente piu' header monitor separato
        self.assertNotIn('class="lxmf-raw-header"', source)
        # menu azioni chat con tre puntini
        self.assertIn('id="chatActionsToggle"', source)
        self.assertIn('id="chatActionsMenu"', source)
        self.assertIn('⋯', source)
        # Pulisci per pannello
        self.assertIn('clearTelemetryPanel()', source)
        self.assertIn('clearMapPanel()', source)
        self.assertIn('clearMonitorLog()', source)
        css = (ROOT / 'messenger/static/rns_lxmf.css').read_text(encoding='utf-8')
        self.assertIn('.chat-actions-menu', css)
        self.assertIn('.telemetry-log-entry', css)
        self.assertIn('.monitor-panel-clear', css)
        self.assertIn('.monitor-panel-head-actions', css)


    def test_telemetry_log_order_clear_and_own_icon(self):
        # Log comandi/telemetria: piu' recenti in alto, con data e ora.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertIn('.reverse().forEach', source)
        self.assertIn('toLocaleDateString()', source)
        self.assertIn('toLocaleTimeString()', source)
        # Pulisci definitivo con conferma lato server.
        self.assertIn("window.confirm(t('clear_telemetry_confirm'))", source)
        self.assertIn("window.confirm(t('clear_packets_confirm'))", source)
        self.assertIn('/clear-commands', source)
        self.assertIn('/api/raw/history/${dest}/clear', source)
        # Icona personale nell'header al posto del pallino grigio.
        self.assertNotIn('id="identityStatus">⚪</span>', source)
        self.assertIn('function updateOwnIdentityIcon(', source)
        self.assertIn('updateOwnIdentityIcon();', source)


    def test_map_markers_compact_precise(self):
        # I marker mappa mostrano solo simbolo + badge hops (in alto a destra),
        # ancorati esattamente sul punto; il nome resta nel popup.
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        self.assertNotIn('iface-map-name', source)
        self.assertIn('class="iface-map-hops">H${escapeHtml(String(hops))}', source)
        self.assertIn('iconSize: [28, 28]', source)
        self.assertIn('iconAnchor: [14, 28]', source)
        # il popup contiene ancora il nome completo
        self.assertIn('escapeHtml(displayName)', source)
        css = (ROOT / 'messenger/static/rns_lxmf.css').read_text(encoding='utf-8')
        self.assertNotIn('.iface-map-name', css)
        self.assertIn('.iface-map-hops', css)
        self.assertIn('top: -9px;', css)
        self.assertIn('right: -9px;', css)


    def test_mdi_subset_has_interface_and_battery_icons(self):
        # Il subset MDI locale deve contenere tutte le icone usate, in
        # particolare quelle dei tipi di interfaccia (marker mappa) e della
        # batteria, altrimenti i marker appaiono come quadrati vuoti.
        css = (ROOT / 'messenger/static/vendor/mdi/mdi-subset.css').read_text(encoding='utf-8')
        for name in ('server-network', 'lan-connect', 'sine-wave', 'web', 'help-network',
                     'server', 'radio-tower', 'radio-handheld',
                     'battery-10', 'battery-50', 'battery-90', 'battery-charging',
                     'antenna', 'robot', 'map-marker', 'account-outline'):
            self.assertIn('.mdi-' + name + '::before', css, name)


    def test_marker_glyph_contrast_and_startup_icon(self):
        # Font MDI con cache-busting (i .woff2 cambiano URL quando il subset cambia).
        css_mdi = (ROOT / 'messenger/static/vendor/mdi/mdi-subset.css').read_text(encoding='utf-8')
        self.assertIn('mdi-subset.woff2?v=', css_mdi)
        self.assertIn('mdi-subset.ttf?v=', css_mdi)
        # Marker contatti: colori ORIGINALI (glifo=foreground, sfondo=background).
        source = (ROOT / 'messenger/templates/lxmf_chat.html').read_text(encoding='utf-8')
        css = (ROOT / 'messenger/static/rns_lxmf.css').read_text(encoding='utf-8')
        self.assertIn("bg: '#' + safeHexColor(peer.appearance[2]", source)
        self.assertIn('--iface-bg:${markerBg}', source)
        self.assertIn('--iface-fg:${markerFg}', source)
        self.assertIn('color: var(--iface-fg, #081018);', css)
        self.assertIn('background: var(--iface-bg, var(--iface-color));', css)
        # Alone di contrasto per il proprio nodo e il marker del peer selezionato.
        self.assertIn('text-shadow: 0 0 2px #fff, 0 0 4px #000;', source)
        # Icona utente nell'header aggiornata dopo il caricamento della config.
        idx = source.index('async function loadTelemetryConfig')
        end = source.index('async function loadConfig', idx)
        block = source[idx:end]
        self.assertIn('updateOwnIdentityIcon();', block)


if __name__ == '__main__':
    unittest.main()
