import 'dart:convert';
import 'dart:io';
import 'dart:math';

import 'package:archive/archive_io.dart';
import 'package:crypto/crypto.dart';
import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:open_filex/open_filex.dart';
import 'package:path/path.dart' as p;
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:sqflite/sqflite.dart';

const appName = 'Dental Archive';
const allFilter = '전체';
const learningStages = [allFilter, '작성중', '공부중', '체화 완료'];

const uiBlue = Color(0xff2563eb);
const uiBg = Color(0xfff8fafc);
const uiSurface = Colors.white;
const uiBorder = Color(0xffe2e8f0);
const uiText = Color(0xff0f172a);
const uiSubtle = Color(0xff64748b);
const phoneBreakpoint = 820.0;
const desktopMaxWidth = 1280.0;
const detailMaxWidth = 1180.0;

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const DentalArchiveViewerApp());
}

class DentalArchiveViewerApp extends StatelessWidget {
  const DentalArchiveViewerApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: appName,
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: uiBlue),
        useMaterial3: true,
        scaffoldBackgroundColor: uiBg,
        appBarTheme: const AppBarTheme(
          centerTitle: false,
          elevation: 0,
          scrolledUnderElevation: 0,
          backgroundColor: uiBg,
          foregroundColor: uiText,
        ),
        filledButtonTheme: FilledButtonThemeData(
          style: FilledButton.styleFrom(
            minimumSize: const Size(48, 48),
            padding: const EdgeInsets.symmetric(horizontal: 18, vertical: 14),
            textStyle: const TextStyle(fontWeight: FontWeight.w700),
          ),
        ),
        floatingActionButtonTheme: const FloatingActionButtonThemeData(
          extendedPadding: EdgeInsets.symmetric(horizontal: 22),
          extendedTextStyle: TextStyle(fontWeight: FontWeight.w700),
        ),
        inputDecorationTheme: InputDecorationTheme(
          contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
          filled: true,
          fillColor: uiSurface,
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
            borderSide: const BorderSide(color: uiBorder),
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
            borderSide: const BorderSide(color: uiBorder),
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(14),
            borderSide: const BorderSide(color: uiBlue, width: 1.4),
          ),
        ),
      ),
      home: const LockGate(),
    );
  }
}

class LockGate extends StatefulWidget {
  const LockGate({super.key});

  @override
  State<LockGate> createState() => _LockGateState();
}

class _LockGateState extends State<LockGate> {
  final _passwordController = TextEditingController();
  final _confirmController = TextEditingController();
  final _security = SecurityStore();
  bool _ready = false;
  bool _hasPassword = false;
  String _message = '';

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final hasPassword = await _security.hasPassword();
    if (!mounted) return;
    setState(() {
      _hasPassword = hasPassword;
      _ready = true;
    });
  }

  @override
  void dispose() {
    _passwordController.dispose();
    _confirmController.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    final password = _passwordController.text.trim();
    if (!_hasPassword) {
      if (password.length < 4) {
        setState(() => _message = '비밀번호는 4자리 이상으로 설정해 주세요.');
        return;
      }
      if (password != _confirmController.text.trim()) {
        setState(() => _message = '비밀번호 확인이 일치하지 않습니다.');
        return;
      }
      await _security.setPassword(password);
      if (!mounted) return;
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (_) => const ArchiveHomeScreen()),
      );
      return;
    }

    final verified = await _security.verifyPassword(password);
    if (!mounted) return;
    if (!verified) {
      setState(() {
        _message = '비밀번호가 맞지 않습니다.';
        _passwordController.clear();
      });
      return;
    }
    Navigator.of(context).pushReplacement(
      MaterialPageRoute(builder: (_) => const ArchiveHomeScreen()),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (!_ready) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }

    return Scaffold(
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, constraints) {
            return SingleChildScrollView(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 24),
              child: ConstrainedBox(
                constraints: BoxConstraints(minHeight: constraints.maxHeight - 48),
                child: Center(
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 440),
                    child: AppCard(
                      padding: const EdgeInsets.all(24),
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          const Icon(Icons.lock_outline, size: 48, color: uiBlue),
                          const SizedBox(height: 16),
                          Text(
                            _hasPassword ? '잠금 해제' : '비밀번호 설정',
                            textAlign: TextAlign.center,
                            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                                  fontWeight: FontWeight.w800,
                                  color: uiText,
                                ),
                          ),
                          const SizedBox(height: 8),
                          Text(
                            _hasPassword
                                ? '모바일 보기 앱을 열려면 비밀번호를 입력해 주세요.'
                                : '이 기기에서 사용할 보기 전용 비밀번호를 설정합니다.',
                            textAlign: TextAlign.center,
                            style: const TextStyle(color: uiSubtle),
                          ),
                          const SizedBox(height: 22),
                          TextField(
                            controller: _passwordController,
                            obscureText: true,
                            decoration: InputDecoration(
                              labelText: _hasPassword ? '비밀번호' : '새 비밀번호',
                              prefixIcon: const Icon(Icons.password_outlined),
                            ),
                            onSubmitted: (_) => _submit(),
                          ),
                          if (!_hasPassword) ...[
                            const SizedBox(height: 12),
                            TextField(
                              controller: _confirmController,
                              obscureText: true,
                              decoration: const InputDecoration(
                                labelText: '비밀번호 확인',
                                prefixIcon: Icon(Icons.verified_user_outlined),
                              ),
                              onSubmitted: (_) => _submit(),
                            ),
                          ],
                          if (_message.isNotEmpty) ...[
                            const SizedBox(height: 12),
                            Text(_message, style: const TextStyle(color: Colors.red)),
                          ],
                          const SizedBox(height: 18),
                          FilledButton(
                            onPressed: _submit,
                            style: FilledButton.styleFrom(
                              minimumSize: const Size.fromHeight(52),
                            ),
                            child: Text(_hasPassword ? '열기' : '설정하고 시작'),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              ),
            );
          },
        ),
      ),
    );
  }
}

class ArchiveHomeScreen extends StatefulWidget {
  const ArchiveHomeScreen({super.key});

  @override
  State<ArchiveHomeScreen> createState() => _ArchiveHomeScreenState();
}

class _ArchiveHomeScreenState extends State<ArchiveHomeScreen> {
  final _repository = MobileArchiveRepository();
  final _searchController = TextEditingController();
  List<ArchiveItem> _items = [];
  List<ArchiveItem> _recentItems = [];
  List<String> _categories = const [allFilter];
  String _category = allFilter;
  String _stage = allFilter;
  String _query = '';
  bool _loading = true;
  String _status = '데스크탑 앱에서 만든 모바일 보기 ZIP을 가져와 주세요.';
  MobileManifest? _manifest;

  @override
  void initState() {
    super.initState();
    _loadArchive();
  }

  @override
  void dispose() {
    _searchController.dispose();
    _repository.close();
    super.dispose();
  }

  Future<void> _loadArchive() async {
    setState(() => _loading = true);
    try {
      final manifest = await _repository.loadPackageIfAvailable();
      final items = await _repository.loadItems();
      final recentItems = await _repository.loadRecentItems(items);
      if (!mounted) return;
      final categories = [allFilter, ...{for (final item in items) item.category}];
      setState(() {
        _manifest = manifest;
        _items = items;
        _recentItems = recentItems;
        _categories = categories;
        if (!_categories.contains(_category)) _category = allFilter;
        _status = manifest == null
            ? '아직 가져온 데이터가 없습니다.'
            : '${manifest.appName} · ${manifest.createdAt} 내보내기';
      });
    } catch (error) {
      if (!mounted) return;
      setState(() => _status = '데이터를 읽지 못했습니다. $error');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _importPackage() async {
    final result = await FilePicker.platform.pickFiles(
      type: FileType.custom,
      allowedExtensions: ['zip'],
      withData: true,
      withReadStream: true,
    );
    if (result == null) return;
    final pickedFile = result.files.single;

    setState(() {
      _loading = true;
      _status = '모바일 보기 패키지를 가져오는 중입니다...';
    });

    try {
      final pickedPath = pickedFile.path;
      if (pickedPath != null) {
        await _repository.importPackage(File(pickedPath));
      } else if (pickedFile.bytes != null) {
        await _repository.importPackageBytes(pickedFile.bytes!);
      } else if (pickedFile.readStream != null) {
        final bytes = <int>[];
        await for (final chunk in pickedFile.readStream!) {
          bytes.addAll(chunk);
        }
        await _repository.importPackageBytes(bytes);
      } else {
        throw const FileSystemException('선택한 ZIP 파일을 읽을 수 없습니다.');
      }
      await _loadArchive();
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('모바일 보기 패키지를 가져왔습니다.')),
      );
    } catch (error) {
      if (!mounted) return;
      setState(() => _status = '가져오기 실패: $error');
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('가져오기 실패: $error')),
      );
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  List<ArchiveItem> get _filteredItems {
    final normalizedQuery = _query.trim().toLowerCase();
    return _items.where((item) {
      if (_category != allFilter && item.category != _category) return false;
      if (_stage != allFilter && item.learningStage != _stage) return false;
      if (normalizedQuery.isEmpty) return true;
      return item.searchText.contains(normalizedQuery);
    }).toList();
  }

  Future<void> _openItem(ArchiveItem item) async {
    await _repository.markRecentlyViewed(item);
    if (!mounted) return;
    await Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ItemDetailScreen(item: item, repository: _repository),
      ),
    );
    final recents = await _repository.loadRecentItems(_items);
    if (!mounted) return;
    setState(() => _recentItems = recents);
  }

  void _clearFilters() {
    setState(() {
      _searchController.clear();
      _query = '';
      _category = allFilter;
      _stage = allFilter;
    });
  }

  @override
  Widget build(BuildContext context) {
    final filteredItems = _filteredItems;
    final compact = MediaQuery.of(context).size.width < phoneBreakpoint;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dental Archive'),
        actions: [
          IconButton(
            tooltip: '데이터 가져오기',
            onPressed: _importPackage,
            icon: const Icon(Icons.file_upload_outlined),
          ),
          IconButton(
            tooltip: '잠금',
            onPressed: () {
              Navigator.of(context).pushReplacement(
                MaterialPageRoute(builder: (_) => const LockGate()),
              );
            },
            icon: const Icon(Icons.lock_outline),
          ),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : SafeArea(
              child: ResponsiveContent(
                maxWidth: desktopMaxWidth,
                child: compact
                    ? _buildPhoneLayout(filteredItems)
                    : _buildTabletLayout(filteredItems),
              ),
            ),
      floatingActionButton: _manifest == null
          ? FloatingActionButton.extended(
              onPressed: _importPackage,
              icon: const Icon(Icons.file_upload_outlined),
              label: const Text('가져오기'),
            )
          : null,
    );
  }

  Widget _buildPhoneLayout(List<ArchiveItem> filteredItems) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(14, 6, 14, 24),
      children: [
        _buildStatusCard(),
        const SizedBox(height: 12),
        _buildFilters(),
        const SizedBox(height: 16),
        if (_recentItems.isNotEmpty) ...[
          _buildRecentSection(),
          const SizedBox(height: 16),
        ],
        _buildItemList(filteredItems),
      ],
    );
  }

  Widget _buildTabletLayout(List<ArchiveItem> filteredItems) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SizedBox(
          width: 380,
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 10, 20, 28),
            children: [
              _buildStatusCard(),
              const SizedBox(height: 12),
              _buildFilters(),
              const SizedBox(height: 16),
              if (_recentItems.isNotEmpty) _buildRecentSection(),
            ],
          ),
        ),
        const VerticalDivider(width: 1, color: uiBorder),
        Expanded(
          child: ListView(
            padding: const EdgeInsets.fromLTRB(24, 10, 24, 28),
            children: [_buildItemList(filteredItems)],
          ),
        ),
      ],
    );
  }

  Widget _buildStatusCard() {
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              const Icon(Icons.local_hospital_outlined, color: uiBlue),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  _manifest?.appName ?? '데이터 없음',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        fontWeight: FontWeight.w800,
                        color: uiText,
                      ),
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          Text(_status, style: const TextStyle(color: uiSubtle)),
          if (_manifest != null) ...[
            const SizedBox(height: 12),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                InfoChip(label: '기록 ${_items.length}개'),
                InfoChip(label: '이미지 ${_manifest!.imageCount}개'),
                InfoChip(label: '첨부 ${_manifest!.attachmentCount}개'),
              ],
            ),
          ],
        ],
      ),
    );
  }

  Widget _buildFilters() {
    return AppCard(
      padding: const EdgeInsets.all(14),
      child: Column(
        children: [
          TextField(
            controller: _searchController,
            decoration: const InputDecoration(
              prefixIcon: Icon(Icons.search),
              labelText: '제목, 태그, 본문 검색',
            ),
            onChanged: (value) => setState(() => _query = value),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            initialValue: _category,
            decoration: const InputDecoration(
              labelText: '카테고리',
              prefixIcon: Icon(Icons.folder_outlined),
            ),
            items: [
              for (final category in _categories)
                DropdownMenuItem(value: category, child: Text(category)),
            ],
            onChanged: (value) => setState(() => _category = value ?? allFilter),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<String>(
            initialValue: _stage,
            decoration: const InputDecoration(
              labelText: '학습 단계',
              prefixIcon: Icon(Icons.school_outlined),
            ),
            items: [
              for (final stage in learningStages)
                DropdownMenuItem(value: stage, child: Text(stage)),
            ],
            onChanged: (value) => setState(() => _stage = value ?? allFilter),
          ),
          const SizedBox(height: 10),
          Align(
            alignment: Alignment.centerRight,
            child: TextButton.icon(
              onPressed: _clearFilters,
              icon: const Icon(Icons.refresh, size: 18),
              label: const Text('필터 초기화'),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildRecentSection() {
    return AppCard(
      padding: const EdgeInsets.all(14),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            '최근 본 항목',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                  color: uiText,
                ),
          ),
          const SizedBox(height: 8),
          for (final item in _recentItems.take(5))
            ListTile(
              dense: true,
              contentPadding: EdgeInsets.zero,
              title: Text(item.title, maxLines: 1, overflow: TextOverflow.ellipsis),
              subtitle: Text('${item.category} · ${item.learningStage}'),
              onTap: () => _openItem(item),
            ),
        ],
      ),
    );
  }

  Widget _buildItemList(List<ArchiveItem> filteredItems) {
    if (_items.isEmpty) {
      return AppCard(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            const Icon(Icons.inventory_2_outlined, size: 42, color: uiSubtle),
            const SizedBox(height: 12),
            const Text('가져온 데이터가 없습니다.'),
            const SizedBox(height: 12),
            FilledButton.icon(
              onPressed: _importPackage,
              icon: const Icon(Icons.file_upload_outlined),
              label: const Text('모바일 패키지 가져오기'),
            ),
          ],
        ),
      );
    }

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: const EdgeInsets.only(left: 4, bottom: 10),
          child: Text(
            '검색 결과 ${filteredItems.length}개',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w800,
                  color: uiText,
                ),
          ),
        ),
        if (filteredItems.isEmpty)
          const AppCard(
            padding: EdgeInsets.all(22),
            child: Center(child: Text('조건에 맞는 기록이 없습니다.')),
          )
        else
          for (final item in filteredItems)
            AppCard(
              margin: const EdgeInsets.only(bottom: 10),
              onTap: () => _openItem(item),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Container(
                    width: 42,
                    height: 42,
                    decoration: BoxDecoration(
                      color: const Color(0xffeff6ff),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Icon(Icons.description_outlined, color: uiBlue),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          item.title,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(
                            color: uiText,
                            fontWeight: FontWeight.w800,
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          '${item.category} · ${item.subcategory} · ${item.learningStage}',
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: const TextStyle(color: uiSubtle, fontSize: 12),
                        ),
                        if (item.preview.isNotEmpty) ...[
                          const SizedBox(height: 6),
                          Text(
                            item.preview,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(color: uiSubtle),
                          ),
                        ],
                      ],
                    ),
                  ),
                  if (item.attachmentCount > 0) ...[
                    const SizedBox(width: 8),
                    InfoChip(
                      label: '${item.attachmentCount}',
                      icon: Icons.attach_file,
                    ),
                  ],
                ],
              ),
            ),
      ],
    );
  }
}

class ItemDetailScreen extends StatefulWidget {
  const ItemDetailScreen({
    required this.item,
    required this.repository,
    super.key,
  });

  final ArchiveItem item;
  final MobileArchiveRepository repository;

  @override
  State<ItemDetailScreen> createState() => _ItemDetailScreenState();
}

class _ItemDetailScreenState extends State<ItemDetailScreen> {
  List<ArchiveAttachment> _attachments = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadAttachments();
  }

  Future<void> _loadAttachments() async {
    final attachments = await widget.repository.loadAttachments(widget.item);
    if (!mounted) return;
    setState(() {
      _attachments = attachments;
      _loading = false;
    });
  }

  Future<void> _openAttachment(ArchiveAttachment attachment) async {
    final localPath = attachment.localPath;
    if (localPath == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('첨부 파일을 찾을 수 없습니다.')),
      );
      return;
    }

    if (attachment.isImage) {
      final images = _attachments.where((item) => item.isImage).toList();
      final index = images.indexWhere((item) => item.localPath == localPath);
      await Navigator.of(context).push(
        MaterialPageRoute(
          builder: (_) => ImageGalleryScreen(
            images: images,
            initialIndex: max(0, index),
          ),
        ),
      );
      return;
    }

    if (!await File(localPath).exists()) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('첨부 파일 경로가 연결되지 않았습니다.')),
      );
      return;
    }

    final result = await OpenFilex.open(localPath);
    if (!mounted || result.type == ResultType.done) return;
    final message = result.message.trim().isEmpty
        ? '이 파일을 열 수 있는 앱을 찾지 못했습니다.'
        : result.message;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message)),
    );
  }

  @override
  Widget build(BuildContext context) {
    final item = widget.item;
    final compact = MediaQuery.of(context).size.width < phoneBreakpoint;

    return Scaffold(
      appBar: AppBar(title: Text(item.title)),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : SafeArea(
              child: ResponsiveContent(
                maxWidth: detailMaxWidth,
                child: compact ? _buildPhoneDetail(item) : _buildTabletDetail(item),
              ),
            ),
    );
  }

  Widget _buildPhoneDetail(ArchiveItem item) {
    return ListView(
      padding: const EdgeInsets.fromLTRB(14, 6, 14, 24),
      children: [
        _buildDetailCard(item),
        const SizedBox(height: 18),
        _buildAttachmentSection(),
      ],
    );
  }

  Widget _buildTabletDetail(ArchiveItem item) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: ListView(
            padding: const EdgeInsets.fromLTRB(24, 10, 20, 28),
            children: [_buildDetailCard(item)],
          ),
        ),
        const VerticalDivider(width: 1, color: uiBorder),
        SizedBox(
          width: 360,
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 10, 24, 28),
            children: [_buildAttachmentSection()],
          ),
        ),
      ],
    );
  }

  Widget _buildDetailCard(ArchiveItem item) {
    return AppCard(
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            item.title,
            style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.w800,
                  color: uiText,
                ),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              InfoChip(label: item.category),
              if (item.subcategory.isNotEmpty) InfoChip(label: item.subcategory),
              InfoChip(label: item.learningStage),
              for (final tag in item.tags) InfoChip(label: '#$tag'),
            ],
          ),
          const SizedBox(height: 20),
          SelectableText(
            item.body.isEmpty ? '내용 없음' : item.body,
            style: const TextStyle(height: 1.6, color: uiText, fontSize: 16),
          ),
        ],
      ),
    );
  }

  Widget _buildAttachmentSection() {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          '첨부 파일',
          style: Theme.of(context).textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w800,
                color: uiText,
              ),
        ),
        const SizedBox(height: 10),
        if (_attachments.isEmpty)
          const AppCard(
            padding: EdgeInsets.all(16),
            child: Text('첨부 파일이 없습니다.'),
          )
        else
          for (final attachment in _attachments) _buildAttachmentTile(attachment),
      ],
    );
  }

  Widget _buildAttachmentTile(ArchiveAttachment attachment) {
    return AppCard(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      onTap: attachment.localPath == null ? null : () => _openAttachment(attachment),
      child: Row(
        children: [
          Icon(
            attachment.isImage ? Icons.image_outlined : Icons.insert_drive_file_outlined,
            color: attachment.localPath == null ? uiSubtle : uiBlue,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  attachment.name,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(fontWeight: FontWeight.w700),
                ),
                const SizedBox(height: 3),
                Text(
                  attachment.caption.isEmpty ? attachment.type : attachment.caption,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: const TextStyle(color: uiSubtle),
                ),
              ],
            ),
          ),
          const Icon(Icons.chevron_right, color: uiSubtle),
        ],
      ),
    );
  }
}

class ImageGalleryScreen extends StatefulWidget {
  const ImageGalleryScreen({
    required this.images,
    required this.initialIndex,
    super.key,
  });

  final List<ArchiveAttachment> images;
  final int initialIndex;

  @override
  State<ImageGalleryScreen> createState() => _ImageGalleryScreenState();
}

class _ImageGalleryScreenState extends State<ImageGalleryScreen> {
  late final PageController _controller;
  late int _index;

  @override
  void initState() {
    super.initState();
    _index = widget.initialIndex;
    _controller = PageController(initialPage: _index);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(
        foregroundColor: Colors.white,
        backgroundColor: Colors.black,
        title: Text('${_index + 1} / ${widget.images.length}'),
      ),
      body: PageView.builder(
        controller: _controller,
        itemCount: widget.images.length,
        onPageChanged: (value) => setState(() => _index = value),
        itemBuilder: (context, index) {
          final image = widget.images[index];
          return InteractiveViewer(
            minScale: 0.5,
            maxScale: 5,
            child: Center(
              child: image.localPath == null
                  ? const Text(
                      '이미지를 찾을 수 없습니다.',
                      style: TextStyle(color: Colors.white),
                    )
                  : Image.file(File(image.localPath!), fit: BoxFit.contain),
            ),
          );
        },
      ),
    );
  }
}

class MobileArchiveRepository {
  Database? _db;
  Directory? _packageDir;
  Map<String, String> _fileMap = {};

  Future<MobileManifest?> loadPackageIfAvailable() async {
    final dir = await _currentPackageDir();
    final dbPath = p.join(dir.path, 'dental_archive.db');
    final manifestPath = p.join(dir.path, 'mobile_manifest.json');
    if (!File(dbPath).existsSync() || !File(manifestPath).existsSync()) {
      return null;
    }

    _packageDir = dir;
    _db ??= await openDatabase(dbPath, readOnly: true);
    await _loadFileIndex(dir);
    final manifestJson = jsonDecode(await File(manifestPath).readAsString());
    return MobileManifest.fromJson(manifestJson as Map<String, dynamic>);
  }

  Future<void> importPackage(File zipFile) async {
    final bytes = await zipFile.readAsBytes();
    await importPackageBytes(bytes);
  }

  Future<void> importPackageBytes(List<int> bytes) async {
    await close();
    final targetDir = await _currentPackageDir();
    if (targetDir.existsSync()) {
      await targetDir.delete(recursive: true);
    }
    await targetDir.create(recursive: true);

    final archive = ZipDecoder().decodeBytes(bytes);
    for (final entry in archive) {
      if (!entry.isFile) continue;
      final safePath = _safeZipPath(entry.name);
      final outputPath = p.join(targetDir.path, safePath);
      final outputFile = File(outputPath);
      await outputFile.parent.create(recursive: true);
      await outputFile.writeAsBytes(entry.content as List<int>);
    }

    final manifest = File(p.join(targetDir.path, 'mobile_manifest.json'));
    final db = File(p.join(targetDir.path, 'dental_archive.db'));
    if (!manifest.existsSync() || !db.existsSync()) {
      throw const FormatException('모바일 보기 패키지 형식이 아닙니다.');
    }

    _packageDir = targetDir;
    _db = await openDatabase(db.path, readOnly: true);
    await _loadFileIndex(targetDir);
  }

  Future<List<ArchiveItem>> loadItems() async {
    final db = _db;
    if (db == null) return [];

    final items = <ArchiveItem>[];
    final categories = await _loadMainCategories(db);

    if (await _tableExists(db, 'clinical_cases')) {
      final clinicalRows = await db.rawQuery('''
        SELECT c.*, s.name AS subcategory_name
        FROM clinical_cases c
        LEFT JOIN clinical_subcategories s ON s.id = c.subcategory_id
        WHERE c.deleted_at IS NULL
        ORDER BY c.updated_at DESC
      ''');
      for (final row in clinicalRows) {
        final id = _intValue(row['id']);
        final categoryId = _intValue(row['main_category_id']);
        final title = _firstNonEmpty([
          row['title'],
          row['diagnosis'],
          row['cc'],
          '제목 없음',
        ]);
        final body = [
          _section('CC', row['cc']),
          _section('진단명', row['diagnosis']),
          _section('치료 계획', row['treatment_plan']),
          _section('기타', row['other_notes']),
        ].where((value) => value.trim().isNotEmpty).join('\n\n');
        items.add(
          ArchiveItem(
            kind: 'clinical',
            id: id,
            category: categories[categoryId] ?? '임상증례',
            subcategory: row['subcategory_name']?.toString() ?? '',
            title: title,
            body: body,
            learningStage: row['learning_stage']?.toString() ?? '작성중',
            createdAt: row['created_at']?.toString() ?? '',
            updatedAt: row['updated_at']?.toString() ?? '',
            tags: await _loadTags('clinical', id),
            attachmentCount: await _countAttachments('clinical', id),
          ),
        );
      }
    }

    await _appendKnowledgeItems(
      db,
      items,
      categories,
      table: 'systemic_diseases',
      kind: 'disease',
      fallbackCategory: '전신질환',
    );
    await _appendKnowledgeItems(
      db,
      items,
      categories,
      table: 'hospital_management',
      kind: 'management',
      fallbackCategory: '병원경영',
    );
    await _appendKnowledgeItems(
      db,
      items,
      categories,
      table: 'custom_knowledge_items',
      kind: 'custom',
      fallbackCategory: '기타',
    );

    items.sort((a, b) => b.updatedAt.compareTo(a.updatedAt));
    return items;
  }

  Future<void> _appendKnowledgeItems(
    Database db,
    List<ArchiveItem> items,
    Map<int, String> categories, {
    required String table,
    required String kind,
    required String fallbackCategory,
  }) async {
    if (!await _tableExists(db, table)) return;
    final rows = await db.rawQuery('''
      SELECT i.*, s.name AS subcategory_name
      FROM $table i
      LEFT JOIN knowledge_subcategories s ON s.id = i.subcategory_id
      WHERE i.deleted_at IS NULL
      ORDER BY i.updated_at DESC
    ''');
    for (final row in rows) {
      final id = _intValue(row['id']);
      final categoryId = _intValue(row['main_category_id']);
      final itemKind = kind == 'custom' ? 'custom:$categoryId' : kind;
      items.add(
        ArchiveItem(
          kind: itemKind,
          id: id,
          category: categories[categoryId] ?? fallbackCategory,
          subcategory: row['subcategory_name']?.toString() ?? '기본',
          title: _firstNonEmpty([row['title'], '제목 없음']),
          body: row['content']?.toString() ?? '',
          learningStage: row['learning_stage']?.toString() ?? '작성중',
          createdAt: row['created_at']?.toString() ?? '',
          updatedAt: row['updated_at']?.toString() ?? '',
          tags: await _loadTags(itemKind, id),
          attachmentCount: await _countAttachments(itemKind, id),
        ),
      );
    }
  }

  Future<Map<int, String>> _loadMainCategories(Database db) async {
    if (!await _tableExists(db, 'main_categories')) return {};
    final rows = await db.query('main_categories');
    final categories = <int, String>{};
    for (final row in rows) {
      categories[_intValue(row['id'])] = row['name']?.toString() ?? '';
    }
    return categories;
  }

  Future<List<String>> _loadTags(String kind, int itemId) async {
    final db = _db;
    if (db == null) return [];
    if (!await _tableExists(db, 'item_tags') || !await _tableExists(db, 'tags')) {
      return [];
    }
    final rows = await db.rawQuery(
      '''
      SELECT t.name
      FROM item_tags it
      JOIN tags t ON t.id = it.tag_id
      WHERE it.item_kind = ? AND it.item_id = ?
      ORDER BY t.name
      ''',
      [kind, itemId],
    );
    return [for (final row in rows) row['name'].toString()];
  }

  Future<int> _countAttachments(String kind, int itemId) async {
    final db = _db;
    if (db == null) return 0;
    var count = 0;
    if (await _tableExists(db, 'item_attachments')) {
      final rows = await db.rawQuery(
        'SELECT COUNT(*) AS count FROM item_attachments WHERE item_kind = ? AND item_id = ?',
        [kind, itemId],
      );
      count += Sqflite.firstIntValue(rows) ?? 0;
    }
    if (kind == 'clinical' && await _tableExists(db, 'case_images')) {
      final rows = await db.rawQuery(
        'SELECT COUNT(*) AS count FROM case_images WHERE case_id = ?',
        [itemId],
      );
      count += Sqflite.firstIntValue(rows) ?? 0;
    }
    return count;
  }

  Future<List<ArchiveAttachment>> loadAttachments(ArchiveItem item) async {
    final db = _db;
    if (db == null) return [];

    final attachments = <ArchiveAttachment>[];
    if (item.kind == 'clinical' && await _tableExists(db, 'case_images')) {
      final rows = await db.query(
        'case_images',
        where: 'case_id = ?',
        whereArgs: [item.id],
        orderBy: 'uploaded_at ASC',
      );
      for (final row in rows) {
        attachments.add(_attachmentFromRow(row, source: 'case_images'));
      }
    }

    if (await _tableExists(db, 'item_attachments')) {
      final rows = await db.query(
        'item_attachments',
        where: 'item_kind = ? AND item_id = ?',
        whereArgs: [item.kind, item.id],
        orderBy: 'uploaded_at ASC',
      );
      for (final row in rows) {
        attachments.add(_attachmentFromRow(row, source: 'item_attachments'));
      }
    }
    return attachments;
  }

  ArchiveAttachment _attachmentFromRow(Map<String, Object?> row, {required String source}) {
    final originalPath = row['file_path']?.toString() ?? '';
    final originalName = row['original_filename']?.toString();
    final localPath = resolveLocalPath(originalPath);
    final name = _firstNonEmpty([
      originalName,
      p.basename(originalPath),
      '첨부 파일',
    ]);
    final type = row['file_category']?.toString() ?? (source == 'case_images' ? 'image' : 'file');
    return ArchiveAttachment(
      name: name,
      type: type,
      caption: row['caption']?.toString() ?? '',
      originalPath: originalPath,
      localPath: localPath,
    );
  }

  String? resolveLocalPath(String originalPath) {
    final packageDir = _packageDir;
    if (packageDir == null || originalPath.isEmpty) return null;
    final normalized = originalPath.replaceAll('\\', '/').toLowerCase();
    final archivePath = _fileMap[normalized];
    if (archivePath == null) return null;
    return p.joinAll([packageDir.path, ...p.posix.split(archivePath)]);
  }

  Future<List<ArchiveItem>> loadRecentItems(List<ArchiveItem> items) async {
    final prefs = await SharedPreferences.getInstance();
    final keys = prefs.getStringList('recent_items') ?? [];
    final byKey = {for (final item in items) item.storageKey: item};
    return [
      for (final key in keys)
        if (byKey[key] != null) byKey[key]!,
    ];
  }

  Future<void> markRecentlyViewed(ArchiveItem item) async {
    final prefs = await SharedPreferences.getInstance();
    final keys = prefs.getStringList('recent_items') ?? [];
    keys.remove(item.storageKey);
    keys.insert(0, item.storageKey);
    await prefs.setStringList('recent_items', keys.take(30).toList());
  }

  Future<void> _loadFileIndex(Directory dir) async {
    final indexFile = File(p.join(dir.path, 'mobile_file_index.json'));
    if (!indexFile.existsSync()) {
      _fileMap = {};
      return;
    }
    final data = jsonDecode(await indexFile.readAsString());
    if (data is! List) {
      _fileMap = {};
      return;
    }
    _fileMap = {
      for (final item in data)
        if (item is Map)
          item['original_path_normalized'].toString(): item['archive_path'].toString(),
    };
  }

  Future<Directory> _currentPackageDir() async {
    final docs = await getApplicationDocumentsDirectory();
    return Directory(p.join(docs.path, 'current_archive'));
  }

  Future<void> close() async {
    await _db?.close();
    _db = null;
  }

  Future<bool> _tableExists(Database db, String table) async {
    final rows = await db.rawQuery(
      "SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?",
      [table],
    );
    return rows.isNotEmpty;
  }

  String _safeZipPath(String name) {
    final normalized = name.replaceAll('\\', '/');
    final parts = p.posix.split(normalized);
    if (p.posix.isAbsolute(normalized) || parts.contains('..') || parts.isEmpty) {
      throw const FormatException('안전하지 않은 ZIP 경로가 있습니다.');
    }
    return p.joinAll(parts);
  }

  static int _intValue(Object? value) {
    if (value is int) return value;
    return int.tryParse(value?.toString() ?? '') ?? 0;
  }

  static String _firstNonEmpty(List<Object?> values) {
    for (final value in values) {
      final text = value?.toString().trim() ?? '';
      if (text.isNotEmpty) return text;
    }
    return '';
  }

  static String _section(String label, Object? value) {
    final text = value?.toString().trim() ?? '';
    return text.isEmpty ? '' : '$label\n$text';
  }
}

class ArchiveItem {
  ArchiveItem({
    required this.kind,
    required this.id,
    required this.category,
    required this.subcategory,
    required this.title,
    required this.body,
    required this.learningStage,
    required this.createdAt,
    required this.updatedAt,
    required this.tags,
    required this.attachmentCount,
  });

  final String kind;
  final int id;
  final String category;
  final String subcategory;
  final String title;
  final String body;
  final String learningStage;
  final String createdAt;
  final String updatedAt;
  final List<String> tags;
  final int attachmentCount;

  String get storageKey => '$kind:$id';

  String get preview {
    final compact = body.replaceAll(RegExp(r'\s+'), ' ').trim();
    if (compact.length <= 120) return compact;
    return '${compact.substring(0, 117)}...';
  }

  String get searchText => [
        title,
        body,
        category,
        subcategory,
        learningStage,
        tags.join(' '),
      ].join(' ').toLowerCase();
}

class ArchiveAttachment {
  ArchiveAttachment({
    required this.name,
    required this.type,
    required this.caption,
    required this.originalPath,
    required this.localPath,
  });

  final String name;
  final String type;
  final String caption;
  final String originalPath;
  final String? localPath;

  bool get isImage {
    final lower = name.toLowerCase();
    return type == 'image' ||
        lower.endsWith('.jpg') ||
        lower.endsWith('.jpeg') ||
        lower.endsWith('.png') ||
        lower.endsWith('.gif') ||
        lower.endsWith('.bmp') ||
        lower.endsWith('.webp');
  }
}

class MobileManifest {
  MobileManifest({
    required this.appName,
    required this.createdAt,
    required this.imageCount,
    required this.attachmentCount,
  });

  final String appName;
  final String createdAt;
  final int imageCount;
  final int attachmentCount;

  factory MobileManifest.fromJson(Map<String, dynamic> json) {
    return MobileManifest(
      appName: json['app_name']?.toString() ?? 'Dental Archive',
      createdAt: json['created_at']?.toString() ?? '',
      imageCount: int.tryParse(json['image_count']?.toString() ?? '') ?? 0,
      attachmentCount: int.tryParse(json['attachment_count']?.toString() ?? '') ?? 0,
    );
  }
}

class SecurityStore {
  static const _passwordHashKey = 'viewer_password_hash';
  static const _passwordSaltKey = 'viewer_password_salt';

  Future<bool> hasPassword() async {
    final prefs = await SharedPreferences.getInstance();
    return (prefs.getString(_passwordHashKey) ?? '').isNotEmpty;
  }

  Future<void> setPassword(String password) async {
    final prefs = await SharedPreferences.getInstance();
    final salt = _randomSalt();
    await prefs.setString(_passwordSaltKey, salt);
    await prefs.setString(_passwordHashKey, _hash(password, salt));
  }

  Future<bool> verifyPassword(String password) async {
    final prefs = await SharedPreferences.getInstance();
    final salt = prefs.getString(_passwordSaltKey) ?? '';
    final hash = prefs.getString(_passwordHashKey) ?? '';
    if (salt.isEmpty || hash.isEmpty) return false;
    return _hash(password, salt) == hash;
  }

  String _randomSalt() {
    final random = Random.secure();
    final bytes = List<int>.generate(16, (_) => random.nextInt(256));
    return base64UrlEncode(bytes);
  }

  String _hash(String password, String salt) {
    return sha256.convert(utf8.encode('$salt:$password')).toString();
  }
}

class ResponsiveContent extends StatelessWidget {
  const ResponsiveContent({
    required this.child,
    this.maxWidth = desktopMaxWidth,
    super.key,
  });

  final Widget child;
  final double maxWidth;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) {
        return Align(
          alignment: Alignment.topCenter,
          child: SizedBox(
            width: min(constraints.maxWidth, maxWidth),
            height: constraints.maxHeight,
            child: child,
          ),
        );
      },
    );
  }
}

class AppCard extends StatelessWidget {
  const AppCard({
    required this.child,
    this.padding = const EdgeInsets.all(16),
    this.margin = EdgeInsets.zero,
    this.onTap,
    super.key,
  });

  final Widget child;
  final EdgeInsetsGeometry padding;
  final EdgeInsetsGeometry margin;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final content = Container(
      margin: margin,
      padding: padding,
      decoration: BoxDecoration(
        color: uiSurface,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: uiBorder),
        boxShadow: const [
          BoxShadow(
            color: Color(0x080f172a),
            blurRadius: 16,
            offset: Offset(0, 8),
          ),
        ],
      ),
      child: child,
    );

    if (onTap == null) return content;
    return Material(
      color: Colors.transparent,
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: onTap,
        child: content,
      ),
    );
  }
}

class InfoChip extends StatelessWidget {
  const InfoChip({
    required this.label,
    this.icon,
    super.key,
  });

  final String label;
  final IconData? icon;

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: const Color(0xfff1f5f9),
        borderRadius: BorderRadius.circular(999),
        border: Border.all(color: uiBorder),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          if (icon != null) ...[
            Icon(icon, size: 14, color: uiSubtle),
            const SizedBox(width: 4),
          ],
          Text(
            label,
            style: const TextStyle(
              color: uiSubtle,
              fontSize: 12,
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
