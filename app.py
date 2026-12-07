# -*- coding: utf-8 -*-
import http.server
import socketserver
import webbrowser
import threading
import socket

PORT = 8090
DAILY_OPERATOR_SALARY = 300


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip


LOCAL_IP = get_local_ip()

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en" id="html-root" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Ibañez Vault — Dashboard & Daily Record</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    colors: {
                        obsidianDark: '#12151C',
                        obsidianCard: '#1E2330',
                        obsidianBorder: '#323B4D',
                        obsidianLight: '#E8ECF2'
                    }
                }
            }
        }
    </script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * { -webkit-tap-highlight-color: transparent; touch-action: manipulation; }
        ::-webkit-scrollbar { width: 5px; height: 5px; }
        ::-webkit-scrollbar-thumb { background: #323B4D; border-radius: 9999px; }
        .obsidian-key {
            border: 2px solid var(--key-border);
            box-shadow: 0 3px 0 var(--key-shadow);
            transition: all 0.08s ease;
        }
        .obsidian-key:active {
            transform: translateY(2px);
            box-shadow: 0 1px 0 var(--key-shadow);
        }
        .dark {
            --key-border: #3A4459;
            --key-shadow: #0A0D14;
        }
        html:not(.dark) {
            --key-border: #94A3B8;
            --key-shadow: #64748B;
        }
    </style>
</head>
<body class="bg-slate-100 dark:bg-obsidianDark text-slate-900 dark:text-obsidianLight min-h-screen flex flex-col items-center font-sans pb-12 transition-colors duration-200">

    <!-- TOAST -->
    <div id="top-toast" class="fixed top-4 left-1/2 -translate-x-1/2 z-50 hidden">
        <div class="bg-indigo-600 text-white px-5 py-2.5 rounded-2xl shadow-xl font-bold text-xs border border-indigo-400 flex items-center gap-2">
            <i class="fa-solid fa-circle-check"></i>
            <span id="top-toast-msg">Saved</span>
        </div>
    </div>

    <!-- SYNC MODAL -->
    <div id="sync-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-center justify-center p-4">
        <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl w-full max-w-lg p-5 space-y-4 shadow-2xl">
            <div class="flex justify-between items-center pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                <h3 class="font-black text-sm text-indigo-400 flex items-center gap-2">
                    <i class="fa-solid fa-share-nodes"></i> Vault Backup & Sync
                </h3>
                <button onclick="closeSyncModal()" class="text-slate-400 hover:text-white"><i class="fa-solid fa-xmark"></i></button>
            </div>
            <p class="text-xs text-slate-400">Copy your vault data to back up or transfer between devices, or paste JSON to restore.</p>
            <textarea id="sync-box" rows="7" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl p-3 text-[11px] font-mono focus:outline-none focus:border-indigo-500"></textarea>
            <div class="grid grid-cols-2 gap-2.5">
                <button onclick="copyVaultJSON()" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-2.5 rounded-xl text-xs obsidian-key">
                    <i class="fa-solid fa-copy mr-1"></i> Copy JSON
                </button>
                <button onclick="importVaultJSON()" class="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black py-2.5 rounded-xl text-xs obsidian-key">
                    <i class="fa-solid fa-file-import mr-1"></i> Import JSON
                </button>
            </div>
        </div>
    </div>

    <!-- ADD SALE MODAL -->
    <div id="sale-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-center justify-center p-4">
        <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl w-full max-w-md p-5 space-y-3.5 shadow-2xl">
            <div class="flex justify-between items-center pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                <h3 class="font-black text-sm text-emerald-400 flex items-center gap-2">
                    <i class="fa-solid fa-cash-register"></i> Log Daily Sale
                </h3>
                <button onclick="closeSaleModal()" class="text-slate-400 hover:text-white"><i class="fa-solid fa-xmark"></i></button>
            </div>
            <div class="space-y-3 text-xs">
                <div>
                    <label class="block text-[10px] font-bold uppercase text-slate-400 mb-1">Date</label>
                    <input type="date" id="sale-date" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                </div>
                <div>
                    <label class="block text-[10px] font-bold uppercase text-slate-400 mb-1">Customer / Label</label>
                    <input type="text" id="sale-customer" value="Walk-in Customer" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                </div>
                <div>
                    <label class="block text-[10px] font-bold uppercase text-slate-400 mb-1">Items / Notes</label>
                    <input type="text" id="sale-items" placeholder="e.g. Rice 2kg, Drinks x3" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                </div>
                <div>
                    <label class="block text-[10px] font-bold uppercase text-emerald-400 mb-1">Amount (₱)</label>
                    <input type="number" id="sale-amount" step="0.01" placeholder="0.00" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 text-base font-black text-emerald-400">
                </div>
            </div>
            <div class="flex gap-2 pt-1">
                <button onclick="closeSaleModal()" class="flex-1 bg-slate-200 dark:bg-obsidianBorder font-bold py-2.5 rounded-xl text-xs obsidian-key">Cancel</button>
                <button onclick="saveSaleEntry()" class="flex-1 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black py-2.5 rounded-xl text-xs obsidian-key">Save Sale</button>
            </div>
        </div>
    </div>

    <!-- LEDGER ROW MODAL (STOCK PURCHASE / ICE / SALARY / TAKE-OUT) -->
    <div id="ledger-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-center justify-center p-4">
        <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl w-full max-w-md p-5 space-y-3.5 shadow-2xl">
            <div class="flex justify-between items-center pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                <h3 class="font-black text-sm text-indigo-400 flex items-center gap-2">
                    <i class="fa-solid fa-book-open"></i> Edit Daily Ledger Row
                </h3>
                <button onclick="closeLedgerModal()" class="text-slate-400 hover:text-white"><i class="fa-solid fa-xmark"></i></button>
            </div>
            <div class="space-y-2.5 text-xs">
                <div>
                    <label class="block text-[10px] font-bold uppercase text-slate-400 mb-1">Date</label>
                    <input type="date" id="le-date" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                </div>
                <div class="grid grid-cols-2 gap-2.5">
                    <div>
                        <label class="block text-[10px] font-bold uppercase text-amber-400 mb-1">Stock Purchase (₱)</label>
                        <input type="number" id="le-stock" step="0.01" value="0" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                    </div>
                    <div>
                        <label class="block text-[10px] font-bold uppercase text-rose-400 mb-1">Ice / Expenses (₱)</label>
                        <input type="number" id="le-ice" step="0.01" value="0" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                    </div>
                </div>
                <div class="grid grid-cols-2 gap-2.5">
                    <div>
                        <label class="block text-[10px] font-bold uppercase text-indigo-400 mb-1">Operator Salary (₱)</label>
                        <input type="number" id="le-salary" step="0.01" value="300" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                    </div>
                    <div>
                        <label class="block text-[10px] font-bold uppercase text-emerald-400 mb-1">Take-Out / Adj (+/- ₱)</label>
                        <input type="number" id="le-takeout" step="0.01" value="0" placeholder="-1750" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                    </div>
                </div>
                <p class="text-[10px] text-slate-400">Use negative values (e.g. <code>-1750</code>) for cash taken out from the store balance.</p>
                <div>
                    <label class="block text-[10px] font-bold uppercase text-slate-400 mb-1">Remarks (+/-)</label>
                    <input type="text" id="le-remarks" placeholder="e.g. take out 1750" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold">
                </div>
            </div>
            <div class="flex gap-2 pt-1">
                <button onclick="closeLedgerModal()" class="flex-1 bg-slate-200 dark:bg-obsidianBorder font-bold py-2.5 rounded-xl text-xs obsidian-key">Cancel</button>
                <button onclick="saveLedgerRow()" class="flex-1 bg-indigo-600 hover:bg-indigo-500 text-white font-black py-2.5 rounded-xl text-xs obsidian-key">Save Row</button>
            </div>
        </div>
    </div>

    <!-- TOP BAR -->
    <header class="sticky top-0 z-30 w-full bg-white/95 dark:bg-obsidianCard/95 backdrop-blur-md border-b-2 border-slate-300 dark:border-obsidianBorder shadow-md">
        <div class="max-w-5xl mx-auto px-3 py-2.5 flex flex-wrap items-center justify-between gap-2">
            <div class="flex items-center gap-2.5">
                <div class="w-9 h-9 rounded-xl bg-indigo-600 text-white flex items-center justify-center shadow-md obsidian-key">
                    <i class="fa-solid fa-vault text-sm"></i>
                </div>
                <div>
                    <h1 class="font-black text-sm leading-tight">Ibañez Vault</h1>
                    <p class="text-[10px] text-amber-400 font-bold">Operator Salary: ₱300 / day</p>
                </div>
            </div>

            <div class="flex items-center gap-1.5">
                <button onclick="openSaleModal()" class="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black px-3 py-1.5 rounded-xl text-xs obsidian-key flex items-center gap-1">
                    <i class="fa-solid fa-plus"></i> Sale
                </button>
                <button onclick="openLedgerModal()" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-3 py-1.5 rounded-xl text-xs obsidian-key flex items-center gap-1">
                    <i class="fa-solid fa-pen-to-square"></i> Ledger
                </button>
                <button onclick="openSyncModal()" class="bg-purple-600 hover:bg-purple-500 text-white font-bold px-2.5 py-1.5 rounded-xl text-xs obsidian-key" title="Sync">
                    <i class="fa-solid fa-share-nodes"></i>
                </button>
                <button onclick="toggleTheme()" class="w-8 h-8 rounded-xl bg-slate-100 dark:bg-[#12151C] text-amber-400 border-2 border-slate-300 dark:border-obsidianBorder obsidian-key flex items-center justify-center" title="Toggle theme">
                    <i id="theme-icon" class="fa-solid fa-sun text-xs"></i>
                </button>
            </div>
        </div>

        <!-- ONLY TWO TABS: DASHBOARD & DAILY RECORD -->
        <div class="max-w-5xl mx-auto px-3 py-2 border-t border-slate-200 dark:border-obsidianBorder/50 flex gap-2">
            <button id="tab-dashboard" onclick="switchTab('dashboard')" class="flex-1 py-2 rounded-xl text-xs font-black bg-indigo-600 text-white obsidian-key flex items-center justify-center gap-1.5">
                <i class="fa-solid fa-gauge-high"></i> Dashboard
            </button>
            <button id="tab-dailyrecord" onclick="switchTab('dailyrecord')" class="flex-1 py-2 rounded-xl text-xs font-black bg-slate-200 dark:bg-[#12151C] text-slate-500 dark:text-slate-400 obsidian-key flex items-center justify-center gap-1.5">
                <i class="fa-solid fa-book"></i> Daily Record
            </button>
        </div>
    </header>

    <!-- MAIN CONTENT -->
    <main class="w-full max-w-5xl mx-auto p-3 space-y-4">

        <!-- DASHBOARD VIEW -->
        <section id="view-dashboard" class="space-y-4">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key">
                <div>
                    <h2 class="text-base font-black">Store Overview</h2>
                    <p id="live-clock" class="text-[11px] text-slate-400 font-medium">Loading clock...</p>
                </div>
                <div class="flex items-center gap-2">
                    <label for="dash-date" class="text-[10px] font-bold uppercase text-slate-400">Date:</label>
                    <input type="date" id="dash-date" onchange="renderDashboard()" class="bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-1.5 text-xs font-bold text-indigo-400">
                </div>
            </div>

            <div class="grid grid-cols-2 lg:grid-cols-4 gap-3">
                <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-1">
                    <span class="text-[10px] font-black uppercase text-slate-400 block">Selected Day Sales</span>
                    <div id="dash-sales" class="text-xl font-black text-emerald-400">₱0</div>
                    <span id="dash-tx-count" class="text-[10px] text-slate-400 block">0 transactions</span>
                </div>

                <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-1">
                    <span class="text-[10px] font-black uppercase text-slate-400 block">Outflows (Stock + Ice + ₱300)</span>
                    <div id="dash-outflows" class="text-xl font-black text-rose-400">₱0</div>
                    <span id="dash-outflow-detail" class="text-[10px] text-slate-400 block">Salary: ₱300</span>
                </div>

                <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-1">
                    <span class="text-[10px] font-black uppercase text-slate-400 block">Day Net Cash Flow</span>
                    <div id="dash-day-net" class="text-xl font-black text-indigo-400">₱0</div>
                    <span class="text-[10px] text-slate-400 block">Sales − Stock − Ice − Salary ± Adj</span>
                </div>

                <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-1">
                    <span class="text-[10px] font-black uppercase text-slate-400 block">Store Running Balance</span>
                    <div id="dash-running-bal" class="text-xl font-black text-amber-400">₱0</div>
                    <span class="text-[10px] text-slate-400 block">Cumulative vault balance</span>
                </div>
            </div>

            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-2.5">
                <div class="flex items-center justify-between">
                    <h3 class="text-xs font-black uppercase tracking-wider text-indigo-400">
                        <i class="fa-solid fa-list-ol mr-1"></i> Sales on Selected Date
                    </h3>
                    <button onclick="switchTab('dailyrecord')" class="text-xs font-bold text-indigo-400 hover:underline">Open Full Daily Record →</button>
                </div>
                <div id="dash-sales-list" class="space-y-2 text-xs"></div>
            </div>
        </section>

        <!-- DAILY RECORD VIEW -->
        <section id="view-dailyrecord" class="hidden space-y-4">
            <div class="grid grid-cols-2 gap-3">
                <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-3.5 obsidian-key">
                    <span class="text-[10px] font-black uppercase text-slate-400 block">Total Recorded Sales</span>
                    <div id="dr-total-sales" class="text-lg font-black text-emerald-400">₱0</div>
                </div>
                <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-3.5 obsidian-key">
                    <span class="text-[10px] font-black uppercase text-slate-400 block">Latest Running Balance</span>
                    <div id="dr-latest-balance" class="text-lg font-black text-indigo-400">₱0</div>
                </div>
            </div>

            <!-- NOTEBOOK LEDGER TABLE -->
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-3">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                    <div>
                        <h3 class="text-xs font-black uppercase tracking-wider text-indigo-400">
                            <i class="fa-solid fa-table-list mr-1"></i> Daily Notebook Sheet
                        </h3>
                        <p class="text-[10px] text-slate-400">Includes automatic ₱300/day operator salary, stock purchase, ice/expenses, and remarks (+/-)</p>
                    </div>
                    <button onclick="openLedgerModal()" class="bg-indigo-600 hover:bg-indigo-500 text-white font-bold px-3 py-1.5 rounded-xl text-xs obsidian-key self-start sm:self-auto">
                        <i class="fa-solid fa-plus mr-1"></i> Add / Edit Row
                    </button>
                </div>

                <div class="overflow-x-auto">
                    <table class="w-full text-xs border-collapse">
                        <thead>
                            <tr class="border-b-2 border-slate-300 dark:border-obsidianBorder text-[10px] font-black uppercase text-slate-400">
                                <th class="py-2 px-2 text-left">Date</th>
                                <th class="py-2 px-2 text-right">Daily Sales</th>
                                <th class="py-2 px-2 text-right">Stock Purch.</th>
                                <th class="py-2 px-2 text-right">Ice / Exp.</th>
                                <th class="py-2 px-2 text-right">Salary</th>
                                <th class="py-2 px-2 text-right">Take-Out (+/-)</th>
                                <th class="py-2 px-2 text-right text-indigo-400">Running Bal.</th>
                                <th class="py-2 px-2 text-left">Remarks (+/-)</th>
                                <th class="py-2 px-2 text-center">Action</th>
                            </tr>
                        </thead>
                        <tbody id="notebook-tbody" class="divide-y divide-slate-200 dark:divide-obsidianBorder/60"></tbody>
                    </table>
                </div>
            </div>

            <!-- NUMBERED DAILY SALES CARDS -->
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 obsidian-key space-y-3">
                <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                    <h3 class="text-xs font-black uppercase tracking-wider text-indigo-400">
                        <i class="fa-solid fa-hashtag mr-1"></i> Numbered Sales per Day
                    </h3>
                    <div class="flex items-center gap-2">
                        <input type="date" id="dr-filter-date" onchange="renderDailyRecord()" class="bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-1 text-xs font-bold text-indigo-400">
                        <button onclick="resetDateFilter()" class="bg-slate-200 dark:bg-obsidianBorder px-2.5 py-1 rounded-xl text-[11px] font-bold obsidian-key">All Dates</button>
                    </div>
                </div>
                <div id="dr-numbered-list" class="space-y-3 text-xs"></div>
            </div>
        </section>

    </main>

    <script>
        const DAILY_SALARY_DEFAULT = 300;
        const STORAGE_KEYS = {
            sales: 'ibanez_v2_sales',
            ledger: 'ibanez_v2_ledger'
        };

        const SEED_SALES = [
            { id: 'S-101', date: '2026-12-06', customer: 'Walk-in Customer', items: 'Rice 5kg, Drinks x2', amount: 564 }
        ];

        const SEED_LEDGER = {
            '2026-12-05': { stockPurchase: 0, iceExpense: 0, salary: DAILY_SALARY_DEFAULT, takeOut: 1729, remarks: 'Opening balance' },
            '2026-12-06': { stockPurchase: 1003, iceExpense: 172, salary: DAILY_SALARY_DEFAULT, takeOut: 0, remarks: '' }
        };

        let sales = JSON.parse(localStorage.getItem(STORAGE_KEYS.sales)) || JSON.parse(JSON.stringify(SEED_SALES));
        let ledger = JSON.parse(localStorage.getItem(STORAGE_KEYS.ledger)) || JSON.parse(JSON.stringify(SEED_LEDGER));

        function persistData() {
            localStorage.setItem(STORAGE_KEYS.sales, JSON.stringify(sales));
            localStorage.setItem(STORAGE_KEYS.ledger, JSON.stringify(ledger));
        }

        function showToast(msg) {
            const toast = document.getElementById('top-toast');
            document.getElementById('top-toast-msg').textContent = msg;
            toast.classList.remove('hidden');
            setTimeout(() => toast.classList.add('hidden'), 2400);
        }

        function toggleTheme() {
            const root = document.getElementById('html-root');
            const icon = document.getElementById('theme-icon');
            const isDark = root.classList.toggle('dark');
            icon.className = isDark ? 'fa-solid fa-sun text-xs' : 'fa-solid fa-moon text-xs';
        }

        function switchTab(tab) {
            const isDash = tab === 'dashboard';
            document.getElementById('view-dashboard').classList.toggle('hidden', !isDash);
            document.getElementById('view-dailyrecord').classList.toggle('hidden', isDash);

            document.getElementById('tab-dashboard').className = isDash
                ? 'flex-1 py-2 rounded-xl text-xs font-black bg-indigo-600 text-white obsidian-key flex items-center justify-center gap-1.5'
                : 'flex-1 py-2 rounded-xl text-xs font-black bg-slate-200 dark:bg-[#12151C] text-slate-500 dark:text-slate-400 obsidian-key flex items-center justify-center gap-1.5';

            document.getElementById('tab-dailyrecord').className = !isDash
                ? 'flex-1 py-2 rounded-xl text-xs font-black bg-indigo-600 text-white obsidian-key flex items-center justify-center gap-1.5'
                : 'flex-1 py-2 rounded-xl text-xs font-black bg-slate-200 dark:bg-[#12151C] text-slate-500 dark:text-slate-400 obsidian-key flex items-center justify-center gap-1.5';

            renderAll();
        }

        function updateClock() {
            const now = new Date();
            document.getElementById('live-clock').textContent =
                now.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: '2-digit' }) +
                ' • ' + now.toTimeString().split(' ')[0];
        }
        setInterval(updateClock, 1000);

        function ensureLedgerDate(dateStr) {
            if (!ledger[dateStr]) {
                ledger[dateStr] = {
                    stockPurchase: 0,
                    iceExpense: 0,
                    salary: DAILY_SALARY_DEFAULT,
                    takeOut: 0,
                    remarks: ''
                };
            }
        }

        function openSaleModal() {
            const selectedDate = document.getElementById('dash-date').value || new Date().toISOString().split('T')[0];
            document.getElementById('sale-date').value = selectedDate;
            document.getElementById('sale-customer').value = 'Walk-in Customer';
            document.getElementById('sale-items').value = '';
            document.getElementById('sale-amount').value = '';
            document.getElementById('sale-modal').classList.remove('hidden');
        }

        function closeSaleModal() {
            document.getElementById('sale-modal').classList.add('hidden');
        }

        function saveSaleEntry() {
            const dateStr = document.getElementById('sale-date').value;
            const customer = document.getElementById('sale-customer').value.trim() || 'Walk-in Customer';
            const items = document.getElementById('sale-items').value.trim() || 'Store sale';
            const amount = parseFloat(document.getElementById('sale-amount').value) || 0;
            if (!dateStr || amount <= 0) {
                return showToast('Enter a valid date and amount.');
            }
            ensureLedgerDate(dateStr);
            sales.push({
                id: 'S-' + Date.now(),
                date: dateStr,
                customer,
                items,
                amount
            });
            persistData();
            closeSaleModal();
            renderAll();
            showToast('Sale logged!');
        }

        function deleteSale(id) {
            sales = sales.filter(s => s.id !== id);
            persistData();
            renderAll();
            showToast('Sale removed.');
        }

        function openLedgerModal(dateStr = null) {
            const target = dateStr || document.getElementById('dr-filter-date').value || document.getElementById('dash-date').value || new Date().toISOString().split('T')[0];
            ensureLedgerDate(target);
            const row = ledger[target];
            document.getElementById('le-date').value = target;
            document.getElementById('le-stock').value = row.stockPurchase || 0;
            document.getElementById('le-ice').value = row.iceExpense || 0;
            document.getElementById('le-salary').value = row.salary !== undefined ? row.salary : DAILY_SALARY_DEFAULT;
            document.getElementById('le-takeout').value = row.takeOut || 0;
            document.getElementById('le-remarks').value = row.remarks || '';
            document.getElementById('ledger-modal').classList.remove('hidden');
        }

        function closeLedgerModal() {
            document.getElementById('ledger-modal').classList.add('hidden');
        }

        function saveLedgerRow() {
            const dateStr = document.getElementById('le-date').value;
            if (!dateStr) return;
            ledger[dateStr] = {
                stockPurchase: parseFloat(document.getElementById('le-stock').value) || 0,
                iceExpense: parseFloat(document.getElementById('le-ice').value) || 0,
                salary: parseFloat(document.getElementById('le-salary').value) || 0,
                takeOut: parseFloat(document.getElementById('le-takeout').value) || 0,
                remarks: document.getElementById('le-remarks').value.trim()
            };
            persistData();
            closeLedgerModal();
            renderAll();
            showToast('Ledger row saved!');
        }

        function openSyncModal() {
            document.getElementById('sync-box').value = JSON.stringify({ sales, ledger }, null, 2);
            document.getElementById('sync-modal').classList.remove('hidden');
        }

        function closeSyncModal() {
            document.getElementById('sync-modal').classList.add('hidden');
        }

        function copyVaultJSON() {
            const box = document.getElementById('sync-box');
            box.select();
            navigator.clipboard.writeText(box.value).then(() => showToast('Vault JSON copied!'));
        }

        function importVaultJSON() {
            try {
                const parsed = JSON.parse(document.getElementById('sync-box').value.trim());
                if (Array.isArray(parsed.sales)) sales = parsed.sales;
                if (parsed.ledger && typeof parsed.ledger === 'object') ledger = parsed.ledger;
                persistData();
                closeSyncModal();
                renderAll();
                showToast('Vault imported!');
            } catch (e) {
                showToast('Invalid JSON format.');
            }
        }

        function computeChronologicalRows() {
            const salesByDate = {};
            sales.forEach(s => {
                if (!salesByDate[s.date]) salesByDate[s.date] = [];
                salesByDate[s.date].push(s);
            });

            const allDates = Array.from(new Set([...Object.keys(salesByDate), ...Object.keys(ledger)])).sort((a, b) => a.localeCompare(b));
            let running = 0;

            return allDates.map(d => {
                const daySalesList = salesByDate[d] || [];
                const daySalesTotal = daySalesList.reduce((sum, item) => sum + (item.amount || 0), 0);
                const row = ledger[d] || { stockPurchase: 0, iceExpense: 0, salary: DAILY_SALARY_DEFAULT, takeOut: 0, remarks: '' };
                const stockPurchase = row.stockPurchase || 0;
                const iceExpense = row.iceExpense || 0;
                const salary = row.salary !== undefined ? row.salary : DAILY_SALARY_DEFAULT;
                const takeOut = row.takeOut || 0;

                // If remarks indicate "take out" and takeOut wasn't entered as negative, keep takeOut direct as +/- cash adjustment
                const netDelta = daySalesTotal - stockPurchase - iceExpense - salary + takeOut;
                running += netDelta;

                return {
                    date: d,
                    salesList: daySalesList,
                    salesTotal: daySalesTotal,
                    stockPurchase,
                    iceExpense,
                    salary,
                    takeOut,
                    netDelta,
                    runningBalance: running,
                    remarks: row.remarks || ''
                };
            });
        }

        function fmtPeso(num) {
            const sign = num < 0 ? '-' : '';
            return `${sign}₱${Math.abs(num).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 2 })}`;
        }

        function renderDashboard() {
            const selectedDate = document.getElementById('dash-date').value || new Date().toISOString().split('T')[0];
            const rowsAsc = computeChronologicalRows();
            const match = rowsAsc.find(r => r.date === selectedDate) || {
                date: selectedDate,
                salesList: [],
                salesTotal: 0,
                stockPurchase: 0,
                iceExpense: 0,
                salary: DAILY_SALARY_DEFAULT,
                takeOut: 0,
                netDelta: -DAILY_SALARY_DEFAULT,
                runningBalance: rowsAsc.length ? rowsAsc[rowsAsc.length - 1].runningBalance : 0,
                remarks: ''
            };

            const totalOutflows = match.stockPurchase + match.iceExpense + match.salary;
            document.getElementById('dash-sales').textContent = fmtPeso(match.salesTotal);
            document.getElementById('dash-tx-count').textContent = `${match.salesList.length} sale(s)`;
            document.getElementById('dash-outflows').textContent = fmtPeso(totalOutflows);
            document.getElementById('dash-outflow-detail').textContent = `Stock ₱${match.stockPurchase} • Ice ₱${match.iceExpense} • Sal ₱${match.salary}`;

            const dayNetEl = document.getElementById('dash-day-net');
            dayNetEl.textContent = fmtPeso(match.netDelta);
            dayNetEl.className = match.netDelta < 0 ? 'text-xl font-black text-rose-400' : 'text-xl font-black text-indigo-400';

            document.getElementById('dash-running-bal').textContent = fmtPeso(match.runningBalance);

            const listEl = document.getElementById('dash-sales-list');
            if (!match.salesList.length) {
                listEl.innerHTML = '<p class="text-slate-400 py-2">No sales recorded for this date yet.</p>';
                return;
            }
            listEl.innerHTML = match.salesList.map((s, idx) => `
                <div class="flex items-center justify-between bg-slate-100 dark:bg-[#12151C] border border-slate-300 dark:border-obsidianBorder rounded-2xl px-3 py-2">
                    <div>
                        <span class="font-black text-indigo-400 mr-1.5">#${idx + 1}</span>
                        <span class="font-bold">${s.customer}</span>
                        <span class="text-slate-400 block text-[11px]">${s.items}</span>
                    </div>
                    <span class="font-black text-emerald-400">${fmtPeso(s.amount)}</span>
                </div>
            `).join('');
        }

        function resetDateFilter() {
            document.getElementById('dr-filter-date').value = '';
            renderDailyRecord();
        }

        function renderDailyRecord() {
            const rowsAsc = computeChronologicalRows();
            const rowsDesc = [...rowsAsc].reverse();

            const overallSales = sales.reduce((sum, s) => sum + (s.amount || 0), 0);
            const latestBal = rowsAsc.length ? rowsAsc[rowsAsc.length - 1].runningBalance : 0;
            document.getElementById('dr-total-sales').textContent = fmtPeso(overallSales);
            document.getElementById('dr-latest-balance').textContent = fmtPeso(latestBal);

            const tbody = document.getElementById('notebook-tbody');
            tbody.innerHTML = rowsDesc.map(r => {
                const takeOutClass = r.takeOut < 0 ? 'text-rose-400' : (r.takeOut > 0 ? 'text-emerald-400' : 'text-slate-400');
                return `
                    <tr class="hover:bg-slate-100/70 dark:hover:bg-[#12151C]/70">
                        <td class="py-2 px-2 font-bold whitespace-nowrap">${r.date}</td>
                        <td class="py-2 px-2 text-right font-bold text-emerald-400 whitespace-nowrap">${fmtPeso(r.salesTotal)}</td>
                        <td class="py-2 px-2 text-right text-amber-400 whitespace-nowrap">${fmtPeso(r.stockPurchase)}</td>
                        <td class="py-2 px-2 text-right text-rose-400 whitespace-nowrap">${fmtPeso(r.iceExpense)}</td>
                        <td class="py-2 px-2 text-right text-indigo-300 font-bold whitespace-nowrap">${fmtPeso(r.salary)}</td>
                        <td class="py-2 px-2 text-right font-bold ${takeOutClass} whitespace-nowrap">${r.takeOut > 0 ? '+' + fmtPeso(r.takeOut) : fmtPeso(r.takeOut)}</td>
                        <td class="py-2 px-2 text-right font-black text-indigo-400 whitespace-nowrap">${fmtPeso(r.runningBalance)}</td>
                        <td class="py-2 px-2 text-slate-400 max-w-[150px] truncate" title="${r.remarks}">${r.remarks || '—'}</td>
                        <td class="py-2 px-2 text-center">
                            <button onclick="openLedgerModal('${r.date}')" class="bg-indigo-500/15 text-indigo-400 font-bold px-2 py-1 rounded-lg text-[10px] obsidian-key">Edit</button>
                        </td>
                    </tr>
                `;
            }).join('') || `<tr><td colspan="9" class="py-4 text-center text-slate-400">No entries yet.</td></tr>`;

            const filterDate = document.getElementById('dr-filter-date').value;
            const filteredDays = filterDate ? rowsDesc.filter(r => r.date === filterDate) : rowsDesc;
            const listEl = document.getElementById('dr-numbered-list');

            if (!filteredDays.length) {
                listEl.innerHTML = '<p class="text-slate-400 py-3 text-center">No records for selected date.</p>';
                return;
            }

            listEl.innerHTML = filteredDays.map(day => {
                const salesCards = day.salesList.length
                    ? day.salesList.map((s, idx) => `
                        <div class="flex items-center justify-between bg-white dark:bg-obsidianCard border border-slate-200 dark:border-obsidianBorder rounded-xl px-3 py-2">
                            <div>
                                <span class="font-mono font-black text-slate-400 mr-1.5">#${idx + 1}</span>
                                <span class="font-bold text-indigo-300">${s.customer}</span>
                                <p class="text-[11px] text-slate-400">${s.items}</p>
                            </div>
                            <div class="flex items-center gap-2.5">
                                <span class="font-black text-emerald-400">${fmtPeso(s.amount)}</span>
                                <button onclick="deleteSale('${s.id}')" class="text-rose-400 hover:text-rose-300 text-xs" title="Delete sale">
                                    <i class="fa-solid fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    `).join('')
                    : '<p class="text-[11px] text-slate-400 italic">No sales logged on this date.</p>';

                return `
                    <div class="bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl p-3.5 space-y-2.5">
                        <div class="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                            <span class="font-black text-indigo-400"><i class="fa-regular fa-calendar mr-1"></i> ${day.date} (${day.salesList.length} sales)</span>
                            <span class="font-black text-emerald-400 text-sm">${fmtPeso(day.salesTotal)}</span>
                        </div>
                        <div class="flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-slate-400">
                            <span>Stock: <strong class="text-amber-400">${fmtPeso(day.stockPurchase)}</strong></span>
                            <span>Ice/Exp: <strong class="text-rose-400">${fmtPeso(day.iceExpense)}</strong></span>
                            <span>Salary: <strong class="text-indigo-300">${fmtPeso(day.salary)}</strong></span>
                            <span>Running Bal: <strong class="text-indigo-400">${fmtPeso(day.runningBalance)}</strong></span>
                        </div>
                        <div class="space-y-1.5">${salesCards}</div>
                    </div>
                `;
            }).join('');
        }

        function renderAll() {
            updateClock();
            renderDashboard();
            renderDailyRecord();
        }

        window.onload = function () {
            const today = new Date().toISOString().split('T')[0];
            document.getElementById('dash-date').value = today;
            renderAll();
        };
    </script>
</body>
</html>
"""


class VaultHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ('/', '/index.html'):
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass


def run_server():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('0.0.0.0', PORT), VaultHandler) as httpd:
        httpd.serve_forever()


if __name__ == '__main__':
    threading.Thread(target=run_server, daemon=True).start()
    webbrowser.open(f'http://127.0.0.1:{PORT}')
    print('\n=======================================================')
    print('  Ibañez Vault (Dashboard & Daily Record) is running!')
    print(f'  Local Link : http://127.0.0.1:{PORT}')
    print(f'  Device Link: http://{LOCAL_IP}:{PORT}')
    print('=======================================================\n')
    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        pass
