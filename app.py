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
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

LOCAL_IP = get_local_ip()

HTML_CONTENT = r"""<!DOCTYPE html>
<html lang="en" id="html-root" class="dark">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Ibañez Store - Obsidian Vault POS & Ledger</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    colors: {
                        obsidianDark: '#12151C',
                        obsidianCard: '#1E2330',
                        obsidianBorder: '#323B4D',
                        obsidianLight: '#E8ECF2',
                        obsidianLightCard: '#FFFFFF',
                        obsidianLightBorder: '#CBD5E1'
                    }
                }
            }
        }
    </script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * { -webkit-tap-highlight-color: transparent; touch-action: manipulation; }
        ::-webkit-scrollbar { width: 4px; height: 4px; }
        ::-webkit-scrollbar-thumb { background: #323B4D; border-radius: 9999px; }
        .no-scrollbar::-webkit-scrollbar { display: none; }
        .no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; -webkit-overflow-scrolling: touch; }

        .obsidian-key {
            border: 2px solid var(--key-border);
            box-shadow: 0 4px 0 var(--key-shadow);
            transition: all 0.08s ease;
            position: relative;
        }
        .obsidian-key:hover {
            transform: translateY(-1px);
            box-shadow: 0 5px 0 var(--key-shadow);
        }
        .obsidian-key:active {
            transform: translateY(3px);
            box-shadow: 0 1px 0 var(--key-shadow);
        }

        .dark {
            --key-border: #3A4459;
            --key-shadow: #0A0D14;
            --card-bg: #1E2330;
            --bg-main: #12151C;
        }
        html:not(.dark) {
            --key-border: #94A3B8;
            --key-shadow: #64748B;
            --card-bg: #FFFFFF;
            --bg-main: #F1F5F9;
        }

        body {
            overscroll-behavior-y: none;
        }
    </style>
</head>
<body class="bg-slate-100 dark:bg-obsidianDark text-slate-900 dark:text-obsidianLight min-h-screen flex flex-col items-center font-sans relative pb-80 transition-colors duration-300">

    <!-- LOGIN MODAL -->
    <div id="login-modal" class="fixed inset-0 z-50 bg-slate-950/90 dark:bg-[#12151C]/95 flex items-center justify-center p-4">
        <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl w-full max-w-sm p-6 space-y-5 shadow-2xl text-center obsidian-key">
            <div class="w-16 h-16 bg-indigo-600 rounded-2xl flex items-center justify-center mx-auto text-white text-3xl shadow-lg shadow-indigo-500/20">
                <i class="fa-solid fa-vault"></i>
            </div>
            <div>
                <h2 class="text-2xl font-black tracking-tight">Ibañez Vault Store</h2>
                <p class="text-xs text-slate-500 dark:text-slate-400 mt-1">Obsidian POS & Ledger System</p>
            </div>
            <div class="space-y-3.5 text-left">
                <div>
                    <label class="text-slate-600 dark:text-slate-400 text-[11px] font-bold block mb-1 uppercase tracking-wider text-center">Select Role</label>
                    <select id="login-role" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3.5 py-2.5 text-sm font-medium focus:outline-none focus:border-indigo-500 text-center">
                        <option value="Admin">Admin / Vault Owner</option>
                        <option value="Store Keeper">Store Keeper</option>
                    </select>
                </div>
                <div>
                    <label class="text-slate-600 dark:text-slate-400 text-[11px] font-bold block mb-1 uppercase tracking-wider text-center">Password</label>
                    <div class="relative flex items-center">
                        <input type="password" id="login-pass" autocomplete="new-password" placeholder="Enter password" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl pl-3.5 pr-10 py-2.5 text-sm font-medium focus:outline-none focus:border-indigo-500 text-center">
                        <button type="button" onclick="togglePasswordVisibility()" class="absolute right-3 text-slate-400 hover:text-slate-200 focus:outline-none">
                            <i id="pass-toggle-icon" class="fa-solid fa-eye"></i>
                        </button>
                    </div>
                </div>
                <div id="login-error" class="hidden text-xs text-rose-500 font-bold text-center">
                    Incorrect password! Please try again.
                </div>
            </div>
            <button onclick="performLogin()" class="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-bold py-3.5 rounded-xl text-xs obsidian-key flex items-center justify-center gap-2">
                <i class="fa-solid fa-key"></i> Unlock Vault
            </button>
        </div>
    </div>

    <!-- TOAST NOTIFICATION -->
    <div id="top-toast" class="fixed top-3 left-1/2 -translate-x-1/2 z-50 hidden transition-all duration-300">
        <div id="top-toast-body" class="bg-indigo-600 text-white px-6 py-3 rounded-2xl shadow-2xl font-black text-sm border-2 border-indigo-400 flex items-center justify-center gap-2">
            <span id="top-toast-msg">Success</span>
        </div>
    </div>

    <!-- DAILY LEDGER ADJUSTMENT MODAL (STOCK PURCHASE / ICE / TAKE-OUT / SALARY) -->
    <div id="ledger-entry-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-center justify-center p-4">
        <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl w-full max-w-md p-5 space-y-3.5 shadow-2xl obsidian-key text-center">
            <div class="flex justify-between items-center pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                <h3 class="font-extrabold text-sm flex items-center gap-2 text-indigo-400 mx-auto">
                    <i class="fa-solid fa-book-open"></i> Daily Ledger / Take-Out Entry
                </h3>
                <button onclick="closeLedgerModal()" class="text-slate-400 hover:text-white"><i class="fa-solid fa-xmark text-base"></i></button>
            </div>

            <div class="space-y-2.5 text-xs text-left">
                <div>
                    <label class="block mb-1 font-bold text-slate-400 text-center">Date</label>
                    <input type="date" id="le-date" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold text-center">
                </div>
                <div class="grid grid-cols-2 gap-2.5 text-center">
                    <div>
                        <label class="block mb-1 font-bold text-amber-400">Stock Purchase (₱)</label>
                        <input type="number" id="le-stock-purchase" value="0" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold text-center">
                    </div>
                    <div>
                        <label class="block mb-1 font-bold text-rose-400">Ice / Misc Expense (₱)</label>
                        <input type="number" id="le-ice-expense" value="0" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold text-center">
                    </div>
                </div>
                <div class="grid grid-cols-2 gap-2.5 text-center">
                    <div>
                        <label class="block mb-1 font-bold text-indigo-400">Staff Salary (₱)</label>
                        <input type="number" id="le-salary" value="300" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold text-center">
                    </div>
                    <div>
                        <label class="block mb-1 font-bold text-emerald-400">Take-Out / Adj (+/- ₱)</label>
                        <input type="number" id="le-adjust" value="0" placeholder="e.g. -1750 or +500" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 font-bold text-center">
                    </div>
                </div>
                <p class="text-[10px] text-slate-400 text-center">Use negative numbers (e.g. <code>-1750</code>) for cash taken out from the store balance.</p>
                <div>
                    <label class="block mb-1 font-bold text-slate-400 text-center">Remarks (+/-)</label>
                    <input type="text" id="le-remarks" placeholder="e.g. take out 1750, restock ice" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-2 text-center">
                </div>
            </div>

            <div class="flex gap-2 pt-2">
                <button onclick="closeLedgerModal()" class="flex-1 bg-slate-200 dark:bg-obsidianBorder font-bold py-2.5 rounded-xl text-xs obsidian-key">Cancel</button>
                <button onclick="saveLedgerEntry()" class="flex-1 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black py-2.5 rounded-xl text-xs obsidian-key shadow-lg">Save Ledger Row</button>
            </div>
        </div>
    </div>

    <!-- EXPORT / IMPORT VAULT SYNC MODAL -->
    <div id="sync-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-center justify-center p-4">
        <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl w-full max-w-lg p-5 space-y-4 shadow-2xl obsidian-key text-center">
            <div class="flex justify-between items-center pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                <h3 class="font-extrabold text-base flex items-center gap-2 text-indigo-400 mx-auto">
                    <i class="fa-solid fa-share-nodes"></i> Export / Import Vault Data
                </h3>
                <button onclick="closeSyncModal()" class="text-slate-400 hover:text-white"><i class="fa-solid fa-xmark text-base"></i></button>
            </div>
            <p class="text-xs text-slate-400">Copy your store vault code below to send via Messenger/Notes to another device, or paste a backup code to sync.</p>
            
            <div class="space-y-2">
                <textarea id="sync-payload-box" rows="6" placeholder="Paste or copy vault JSON data here..." class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl p-3 text-[10px] font-mono focus:outline-none focus:border-indigo-500"></textarea>
            </div>

            <div class="grid grid-cols-2 gap-2">
                <button onclick="copyVaultDataToClipboard()" class="bg-indigo-600 hover:bg-indigo-500 text-white font-black py-3 rounded-xl text-xs obsidian-key shadow-lg flex items-center justify-center gap-1.5">
                    <i class="fa-solid fa-copy"></i> Copy Vault Code
                </button>
                <button onclick="importVaultDataFromBox()" class="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black py-3 rounded-xl text-xs obsidian-key shadow-lg flex items-center justify-center gap-1.5">
                    <i class="fa-solid fa-file-import"></i> Load / Import Code
                </button>
            </div>
        </div>
    </div>

    <!-- CHECKOUT & TRANSACTION RECEIPT MODAL -->
    <div id="receipt-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex flex-col items-center justify-center p-4 overflow-y-auto">
        <div id="receipt-card-content" class="bg-white dark:bg-obsidianCard border-2 border-indigo-500/50 rounded-3xl w-full max-w-sm p-6 space-y-4 shadow-2xl obsidian-key text-center mx-auto">
            <div class="border-b-2 border-dashed border-slate-300 dark:border-obsidianBorder pb-3 space-y-1">
                <div class="w-12 h-12 bg-indigo-600 text-white rounded-2xl flex items-center justify-center mx-auto text-xl shadow-md">
                    <i class="fa-solid fa-store"></i>
                </div>
                <h3 class="text-lg font-black tracking-wider uppercase text-indigo-400">Ibañez Store</h3>
                <p class="text-[10px] text-slate-400 font-medium">Official Transaction Receipt</p>
                <div class="text-[10px] text-slate-400 font-bold pt-1 flex justify-between">
                    <span id="rcpt-id">TX-000</span>
                    <span id="rcpt-date">2026-12-07 | 00:00:00</span>
                </div>
            </div>

            <div class="text-left bg-slate-100 dark:bg-[#12151C] p-2.5 rounded-xl border border-slate-300 dark:border-obsidianBorder flex justify-between items-center text-xs">
                <span class="text-slate-400 font-bold uppercase tracking-wider text-[10px]">Customer:</span>
                <span class="font-black text-indigo-400" id="rcpt-customer">Walk-in Customer</span>
            </div>

            <div class="space-y-2 text-xs text-left max-h-56 overflow-y-auto pr-1">
                <div class="flex justify-between font-black text-[10px] text-slate-400 border-b border-slate-200 dark:border-obsidianBorder pb-1 uppercase">
                    <span>ITEMS & DESCRIPTION</span>
                    <span class="text-right">AMOUNT</span>
                </div>
                <div id="rcpt-items-breakdown" class="space-y-1.5 font-medium"></div>
            </div>

            <div class="bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl p-4 space-y-2 text-xs text-left">
                <div class="flex justify-between"><span class="text-slate-400 font-bold">Payment Method:</span><span class="font-black text-emerald-400" id="rcpt-type">Paid (Cash)</span></div>
                <div class="flex justify-between"><span class="text-slate-400 font-bold">Total Bill:</span><span class="font-black text-base" id="rcpt-total">₱0</span></div>
                <div class="flex justify-between"><span class="text-slate-400 font-bold">Cash Received:</span><span class="font-bold text-indigo-400" id="rcpt-cash">₱0</span></div>
                <div class="flex justify-between pt-2 border-t border-dashed border-slate-300 dark:border-obsidianBorder"><span class="font-black text-slate-300">Change Due:</span><span class="font-black text-lg text-emerald-400" id="rcpt-change">₱0</span></div>
            </div>

            <p class="text-[10px] text-slate-400 italic font-medium">Thank you for shopping with us!</p>
        </div>

        <div class="w-full max-w-sm mt-3 grid grid-cols-2 gap-2 mx-auto">
            <button onclick="saveReceiptToGallery()" class="w-full bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black py-3 px-2 rounded-xl text-[11px] obsidian-key shadow-lg flex items-center justify-center gap-1.5">
                <i class="fa-solid fa-download"></i> Save Gallery
            </button>
            <button onclick="closeReceiptModal()" class="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-black py-3 px-2 rounded-xl text-[11px] obsidian-key shadow-lg flex items-center justify-center gap-1.5">
                <i class="fa-solid fa-check"></i> Close
            </button>
        </div>
    </div>

    <!-- FIXED TOP NAVIGATION HEADER CONTAINER -->
    <div class="sticky top-0 z-40 bg-white/95 dark:bg-obsidianCard/95 backdrop-blur-md border-b-2 border-slate-300 dark:border-obsidianBorder shadow-xl transition-colors duration-300 w-full flex flex-col items-center">
        <header class="max-w-4xl w-full px-3 py-2.5 flex flex-wrap justify-between items-center gap-2">
            <div class="flex items-center space-x-2.5 mx-auto sm:mx-0">
                <div class="w-9 h-9 rounded-xl bg-indigo-600 flex items-center justify-center text-white text-base shadow-lg obsidian-key">
                    <i class="fa-solid fa-vault"></i>
                </div>
                <div class="text-center sm:text-left">
                    <h1 class="font-black text-sm leading-tight">Ibañez Vault</h1>
                    <p class="text-[9px] text-indigo-400 font-bold tracking-wide">POS & Ledger • ₱300/day Salary</p>
                </div>
            </div>

            <div class="flex items-center justify-center gap-1.5 flex-wrap mx-auto sm:mx-0">
                <button onclick="saveChangesToVault()" class="bg-emerald-600 hover:bg-emerald-500 text-white text-[11px] font-bold px-2.5 py-1.5 rounded-xl obsidian-key flex items-center gap-1 active:scale-95 shadow-md" title="Save changes">
                    <i class="fa-solid fa-floppy-disk text-xs"></i> Save
                </button>
                <button onclick="openSyncModal()" class="bg-purple-600 hover:bg-purple-500 text-white text-[11px] font-bold px-2.5 py-1.5 rounded-xl obsidian-key flex items-center gap-1 active:scale-95 shadow-md" title="Sync Vault">
                    <i class="fa-solid fa-share-nodes text-xs"></i> Sync
                </button>
                <button onclick="openQuickActionModal()" class="bg-indigo-600 hover:bg-indigo-500 text-white text-[11px] font-bold px-3 py-1.5 rounded-xl obsidian-key flex items-center gap-1 active:scale-95 shadow-md">
                    <i class="fa-solid fa-plus text-xs"></i> Add
                </button>
                <button onclick="toggleTheme()" class="w-8 h-8 bg-slate-100 dark:bg-[#12151C] hover:bg-slate-200 text-amber-500 border-2 border-slate-300 dark:border-obsidianBorder rounded-xl obsidian-key flex items-center justify-center">
                    <i class="fa-solid fa-sun text-xs" id="theme-icon"></i>
                </button>
                <button onclick="logout()" class="w-8 h-8 bg-slate-100 dark:bg-[#12151C] text-rose-500 border-2 border-slate-300 dark:border-obsidianBorder rounded-xl obsidian-key flex items-center justify-center">
                    <i class="fa-solid fa-right-from-bracket text-xs"></i>
                </button>
            </div>
        </header>

        <!-- Navigation Tabs Ribbon -->
        <div class="max-w-4xl w-full px-3 py-1.5 border-t border-slate-200 dark:border-obsidianBorder/40 overflow-x-auto no-scrollbar flex justify-start sm:justify-center">
            <nav class="flex space-x-1.5 whitespace-nowrap">
                <button onclick="switchTab('dashboard')" id="tab-btn-dashboard" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-indigo-600 text-white">Dashboard</button>
                <button onclick="switchTab('pos')" id="tab-btn-pos" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400">POS</button>
                <button onclick="switchTab('dailyrecord')" id="tab-btn-dailyrecord" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400">Daily Record</button>
                <button onclick="switchTab('transactions')" id="tab-btn-transactions" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400">Transactions</button>
                <button onclick="switchTab('inventory')" id="tab-btn-inventory" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400">Inventory</button>
                <button onclick="switchTab('expenses')" id="tab-btn-expenses" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400">Expenses</button>
                <button onclick="switchTab('utang')" id="tab-btn-utang" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400">Utang</button>
                <button onclick="switchTab('pl')" id="tab-btn-pl" class="nav-btn text-xs font-bold px-3 py-1.5 rounded-xl obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400"><i class="fa-solid fa-chart-line mr-1"></i> P&L</button>
            </nav>
        </div>
    </div>

    <!-- MAIN WORKSPACE -->
    <main class="flex-1 max-w-4xl w-full mx-auto p-3 space-y-4 text-center">

        <!-- DASHBOARD TAB -->
        <section id="view-dashboard" class="space-y-4">
            <div class="flex flex-col sm:flex-row justify-between items-center pt-1 gap-2">
                <div class="text-center sm:text-left">
                    <h1 id="dash-greeting" class="text-xl font-black tracking-tight">Hi, Administrator</h1>
                    <div class="flex items-center justify-center sm:justify-start gap-2 mt-1 flex-wrap">
                        <span id="dash-role-pill" class="inline-block px-2.5 py-0.5 rounded-md text-[10px] font-black bg-indigo-600/20 text-indigo-400 border border-indigo-500/30">Administrator</span>
                        <span class="inline-block px-2.5 py-0.5 rounded-md text-[10px] font-black bg-amber-500/20 text-amber-400 border border-amber-500/30">Operator Salary: ₱300/day</span>
                        <span id="live-date-timestamp" class="text-[10px] font-bold text-slate-400 bg-white dark:bg-obsidianCard px-2 py-0.5 rounded-md border-2 border-slate-300 dark:border-obsidianBorder">December 07, 2026 | 00:00:00</span>
                    </div>
                </div>
                <div class="text-center sm:text-right bg-white dark:bg-obsidianCard px-3 py-2 rounded-2xl border-2 border-slate-300 dark:border-obsidianBorder obsidian-key w-full sm:w-auto">
                    <span class="text-[9px] uppercase font-black text-slate-400 tracking-wider block">LIVE TODAY</span>
                    <div id="dash-today-sales" class="text-lg font-black text-emerald-400">₱0</div>
                    <span id="dash-today-count" class="text-[10px] text-slate-400 block font-bold">0 sales</span>
                </div>
            </div>

            <!-- DASHBOARD STAT CARDS GRID -->
            <div class="grid grid-cols-2 gap-3 text-center">
                <div class="p-3.5 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl relative space-y-1.5 obsidian-key flex flex-col items-center">
                    <span class="text-[9px] font-black text-slate-400 tracking-wider uppercase w-full text-left">TODAY REVENUE</span>
                    <div id="dash-revenue" class="text-xl font-black text-emerald-400">₱0</div>
                    <p class="text-[10px] text-slate-400 font-medium">Completed sales</p>
                </div>

                <div class="p-3.5 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl relative space-y-1.5 obsidian-key flex flex-col items-center">
                    <span class="text-[9px] font-black text-slate-400 tracking-wider uppercase w-full text-left">TODAY COSTS + ₱300 SALARY</span>
                    <div id="dash-expenses" class="text-xl font-black text-rose-500">₱0</div>
                    <p class="text-[10px] text-slate-400 font-medium">Expenses & operator pay</p>
                </div>

                <div class="p-3.5 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl relative space-y-1.5 obsidian-key flex flex-col items-center">
                    <span class="text-[9px] font-black text-slate-400 tracking-wider uppercase w-full text-left">GROSS PROFIT</span>
                    <div class="flex items-baseline justify-center gap-1">
                        <div id="dash-profit" class="text-xl font-black text-indigo-400">₱0</div>
                        <span id="dash-profit-pct" class="text-[10px] font-bold text-emerald-400 bg-emerald-500/10 px-1.5 py-0.5 rounded-md">(0%)</span>
                    </div>
                    <p class="text-[10px] text-slate-400 font-medium">Sales minus COGS</p>
                </div>

                <div class="p-3.5 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl relative space-y-1.5 obsidian-key flex flex-col items-center">
                    <span class="text-[9px] font-black tracking-wider uppercase text-emerald-400 w-full text-left">NET WIN / LOSS</span>
                    <div id="dash-net-winloss" class="text-xl font-black text-emerald-400">₱0</div>
                    <p class="text-[10px] text-slate-400 font-medium">Profit minus costs & salary</p>
                </div>
            </div>

            <!-- Recent Sales Section -->
            <div class="space-y-2 text-left">
                <div class="flex justify-between items-center">
                    <span class="text-[10px] font-black text-slate-400 tracking-wider uppercase">RECENT SALES</span>
                    <button onclick="switchTab('transactions')" class="text-xs font-bold text-indigo-400 hover:underline">See all</button>
                </div>
                <div id="dash-recent-list" class="space-y-2"></div>
            </div>
        </section>

        <!-- POS TERMINAL TAB -->
        <section id="view-pos" class="hidden space-y-3 relative pb-80 text-center">
            <div class="sticky top-[102px] z-30 bg-slate-100/95 dark:bg-obsidianDark/95 backdrop-blur-md py-2 space-y-2 transition-colors">
                <div class="relative">
                    <i class="fa-solid fa-magnifying-glass absolute left-3.5 top-3.5 text-slate-400 text-xs"></i>
                    <input type="text" id="pos-search" oninput="renderPOSGrid()" placeholder="Search products..." class="w-full bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl pl-9 pr-4 py-2.5 text-xs placeholder-slate-400 focus:outline-none focus:border-indigo-500 shadow-inner obsidian-key text-center sm:text-left">
                </div>
            </div>

            <div id="pos-products-grid" class="grid grid-cols-3 gap-2 pt-1 text-left"></div>

            <!-- STICKY CART TOOLBAR -->
            <div class="fixed bottom-0 left-0 right-0 z-40 bg-white/95 dark:bg-obsidianCard/95 backdrop-blur-md border-t-2 border-indigo-500/50 p-3 shadow-2xl transition-colors duration-300 flex justify-center">
                <div class="max-w-4xl w-full mx-auto space-y-2.5 px-1 text-left">
                    <div class="flex justify-between items-center px-1">
                        <div class="flex items-center gap-1.5">
                            <i class="fa-solid fa-cart-shopping text-indigo-400 text-xs"></i>
                            <span class="text-xs font-black tracking-wide">Cart Summary</span>
                            <span id="pos-cart-badge" class="px-1.5 py-0.2 rounded-full bg-indigo-600 text-white font-black text-[10px]">0</span>
                        </div>
                        <button onclick="clearCart()" class="text-[10px] font-black text-rose-500 px-2 py-0.5 rounded-lg bg-rose-500/10 border border-rose-500/20 flex items-center gap-1 obsidian-key">
                            <i class="fa-solid fa-trash-can text-[9px]"></i> Clear
                        </button>
                    </div>

                    <div id="pos-cart-list" class="flex gap-2 overflow-x-auto no-scrollbar py-1 items-center min-h-[46px] scroll-smooth">
                        <p class="text-xs text-slate-400 text-center w-full my-auto">No items in cart yet.</p>
                    </div>

                    <div class="space-y-2">
                        <input type="text" id="pos-customer-input" placeholder="Customer Name (Optional for Cash, Required for Utang)" class="w-full bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-1.5 text-xs placeholder-slate-400 focus:outline-none focus:border-indigo-500 shadow-inner text-center sm:text-left">
                        <div class="flex justify-between items-center">
                            <div class="text-left">
                                <span class="text-[9px] text-slate-400 font-bold block uppercase tracking-wider">TOTAL BILL:</span>
                                <div id="pos-total-display" class="text-xl font-black text-emerald-400">₱0</div>
                            </div>
                            <div class="flex gap-2">
                                <button onclick="checkout('Paid')" class="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black px-4 py-2.5 rounded-xl text-xs obsidian-key active:scale-95 flex items-center gap-1 shadow-lg">
                                    <i class="fa-solid fa-money-bill-check text-xs"></i> Pay Cash
                                </button>
                                <button onclick="checkout('Utang')" class="bg-amber-500 hover:bg-amber-400 text-slate-950 font-black px-4 py-2.5 rounded-xl text-xs obsidian-key active:scale-95 flex items-center gap-1 shadow-lg">
                                    <i class="fa-solid fa-hand-holding-dollar text-xs"></i> Utang
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- DAILY RECORD TAB (NOTEBOOK SHEET + NUMBERED DAILY SALES) -->
        <section id="view-dailyrecord" class="hidden space-y-4 text-center">
            <div class="grid grid-cols-2 gap-2.5">
                <div class="p-3.5 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl space-y-1 obsidian-key flex flex-col items-center">
                    <span class="text-[9px] font-black text-slate-400 uppercase tracking-wider">OVERALL SALES TOTAL</span>
                    <div id="dailyrecord-overall-total" class="text-xl font-black text-emerald-400">₱0</div>
                </div>
                <div class="p-3.5 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl space-y-1 obsidian-key flex flex-col items-center">
                    <span class="text-[9px] font-black text-slate-400 uppercase tracking-wider">LATEST RUNNING BALANCE</span>
                    <div id="dailyrecord-running-balance" class="text-xl font-black text-indigo-400">₱0</div>
                </div>
            </div>

            <!-- NOTEBOOK LEDGER TABLE -->
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 space-y-3 obsidian-key text-left">
                <div class="flex flex-col sm:flex-row justify-between items-center gap-2 pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                    <div>
                        <h3 class="font-bold text-xs uppercase tracking-wider text-indigo-400">
                            <i class="fa-solid fa-book mr-1"></i> Daily Notebook Sheet (₱300/day Salary)
                        </h3>
                        <p class="text-[10px] text-slate-400">Tracks Daily Sales, Stock Purchase, Ice/Expenses, Salary, Running Balance & Remarks (+/-)</p>
                    </div>
                    <button onclick="openLedgerModal()" class="bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-black px-3 py-1.5 rounded-xl text-[11px] obsidian-key flex items-center gap-1">
                        <i class="fa-solid fa-plus"></i> Add Stock / Take-Out
                    </button>
                </div>

                <div class="overflow-x-auto">
                    <table class="w-full text-[11px] border-collapse">
                        <thead>
                            <tr class="border-b-2 border-slate-300 dark:border-obsidianBorder text-slate-400 uppercase text-[9px] font-black">
                                <th class="py-2 px-1.5 text-left">Date</th>
                                <th class="py-2 px-1.5 text-right">Daily Sales</th>
                                <th class="py-2 px-1.5 text-right">Stock Purch.</th>
                                <th class="py-2 px-1.5 text-right">Ice / Exp.</th>
                                <th class="py-2 px-1.5 text-right">Salary</th>
                                <th class="py-2 px-1.5 text-right">Take-Out (+/-)</th>
                                <th class="py-2 px-1.5 text-right text-indigo-400">Running Bal.</th>
                                <th class="py-2 px-1.5 text-left">Remarks (+/-)</th>
                                <th class="py-2 px-1.5 text-center">Edit</th>
                            </tr>
                        </thead>
                        <tbody id="notebook-sheet-body" class="divide-y divide-slate-200 dark:divide-obsidianBorder/60 font-medium"></tbody>
                    </table>
                </div>
            </div>

            <!-- NUMBERED DAILY SALES BREAKDOWN -->
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 space-y-3 obsidian-key text-left">
                <div class="flex flex-col sm:flex-row justify-between items-center gap-2 pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                    <h3 class="font-bold text-xs uppercase tracking-wider text-indigo-400"><i class="fa-solid fa-calendar-days mr-1"></i> Numbered Daily Sales</h3>
                    <div class="flex items-center gap-2 w-full sm:w-auto">
                        <input type="date" id="dailyrecord-date-filter" onchange="renderDailyRecord()" class="w-full sm:w-auto bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-xl px-3 py-1 text-xs font-bold text-indigo-400 focus:outline-none text-center">
                        <button onclick="clearDailyRecordFilter()" class="text-[10px] font-bold bg-slate-200 dark:bg-obsidianBorder px-2.5 py-1 rounded-xl obsidian-key">Reset</button>
                    </div>
                </div>
                <div id="dailyrecord-list" class="space-y-2 text-xs py-1"></div>
            </div>
        </section>

        <!-- TRANSACTIONS TAB -->
        <section id="view-transactions" class="hidden space-y-4 text-center">
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 space-y-3 obsidian-key text-left">
                <h2 class="font-bold text-sm flex items-center gap-2 justify-center sm:justify-start">
                    <i class="fa-solid fa-receipt text-indigo-400"></i> Transactions Log
                </h2>
                <div id="full-transactions-list" class="space-y-2.5 pt-1"></div>
            </div>
        </section>

        <!-- INVENTORY TAB -->
        <section id="view-inventory" class="hidden space-y-4 text-center">
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 space-y-3 obsidian-key text-left">
                <h2 class="font-bold text-sm text-indigo-400">Inventory Items</h2>
                <div id="inventory-list" class="space-y-2.5 pt-1"></div>
            </div>
        </section>

        <!-- EXPENSES TAB -->
        <section id="view-expenses" class="hidden space-y-4 text-center">
            <div class="p-4 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl space-y-1 obsidian-key flex flex-col items-center">
                <span class="text-[9px] font-black text-slate-400 uppercase tracking-wider">TOTAL RECORDED EXPENSES</span>
                <div id="total-expenses-display" class="text-2xl font-black text-rose-500">₱0</div>
            </div>
            <div id="expenses-list-container" class="space-y-2 text-left"></div>
        </section>

        <!-- UTANG TAB -->
        <section id="view-utang" class="hidden space-y-4 text-center">
            <div class="p-4 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl space-y-1 obsidian-key flex flex-col items-center">
                <span class="text-[9px] font-black text-slate-400 uppercase tracking-wider">TOTAL UNCOLLECTED</span>
                <div id="total-utang-display" class="text-2xl font-black text-amber-400">₱0</div>
            </div>
            <div id="utang-list-container" class="space-y-2.5 text-left"></div>
        </section>

        <!-- P&L REPORT TAB -->
        <section id="view-pl" class="hidden space-y-4 text-center">
            <div class="bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl p-4 space-y-3 obsidian-key text-left">
                <h2 class="font-bold text-sm text-indigo-400">Profit & Loss Summary (Includes ₱300/day Salary)</h2>
                <div class="grid grid-cols-2 gap-2.5 text-center">
                    <div class="p-3 bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl space-y-1 obsidian-key flex flex-col items-center">
                        <span class="text-[9px] font-black text-slate-400 uppercase tracking-wider">GROSS PROFIT</span>
                        <div id="pl-monthly-profit" class="text-lg font-black text-emerald-400">₱0</div>
                    </div>
                    <div class="p-3 bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl space-y-1 obsidian-key flex flex-col items-center">
                        <span class="text-[9px] font-black text-slate-400 uppercase tracking-wider">NET WIN / LOSS (AFTER SALARY)</span>
                        <div id="pl-monthly-net" class="text-lg font-black text-indigo-400">₱0</div>
                    </div>
                </div>
            </div>
        </section>

    </main>

    <!-- QUICK ACTIONS MODAL -->
    <div id="quick-action-modal" class="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm hidden flex items-end sm:items-center justify-center p-0 sm:p-4">
        <div class="bg-white dark:bg-obsidianCard border-t-2 sm:border-2 border-slate-300 dark:border-obsidianBorder rounded-t-3xl sm:rounded-3xl w-full max-w-md p-4 space-y-2.5 shadow-2xl obsidian-key text-center">
            <div class="flex justify-between items-center pb-2 border-b border-slate-200 dark:border-obsidianBorder">
                <h3 class="font-black text-base mx-auto sm:mx-0">Vault Quick Actions</h3>
                <button onclick="closeQuickActionModal()" class="w-7 h-7 bg-slate-100 dark:bg-obsidianBorder rounded-xl flex items-center justify-center text-slate-400 hover:text-white obsidian-key">
                    <i class="fa-solid fa-xmark text-xs"></i>
                </button>
            </div>
            <div class="space-y-2 text-xs text-left">
                <button onclick="switchTab('pos'); closeQuickActionModal();" class="w-full bg-slate-100 dark:bg-[#12151C] p-3 rounded-2xl border-2 border-slate-300 dark:border-obsidianBorder flex items-center justify-between text-left obsidian-key">
                    <div><span class="font-bold text-xs block">New Sale</span><span class="text-[10px] text-slate-400">Open POS terminal</span></div>
                    <i class="fa-solid fa-chevron-right text-slate-400 text-xs"></i>
                </button>
                <button onclick="openLedgerModal(); closeQuickActionModal();" class="w-full bg-slate-100 dark:bg-[#12151C] p-3 rounded-2xl border-2 border-slate-300 dark:border-obsidianBorder flex items-center justify-between text-left obsidian-key">
                    <div><span class="font-bold text-xs block">Log Stock Purchase / Ice / Take-Out (+/-)</span><span class="text-[10px] text-slate-400">Update daily notebook running balance</span></div>
                    <i class="fa-solid fa-chevron-right text-slate-400 text-xs"></i>
                </button>
                <button onclick="openSyncModal(); closeQuickActionModal();" class="w-full bg-slate-100 dark:bg-[#12151C] p-3 rounded-2xl border-2 border-slate-300 dark:border-obsidianBorder flex items-center justify-between text-left obsidian-key">
                    <div><span class="font-bold text-xs block">Export / Import Vault</span><span class="text-[10px] text-slate-400">Backup or sync vault JSON</span></div>
                    <i class="fa-solid fa-chevron-right text-slate-400 text-xs"></i>
                </button>
            </div>
        </div>
    </div>

    <script>
        const DAILY_SALARY_RATE = 300;
        let currentRole = 'Admin';
        const PASSWORDS = { 'Admin': '12345bert', 'Store Keeper': 'store123' };

        const DEFAULT_PRODUCTS = [
            { id: '1', name: 'Bear Brand 33g', category: 'Dairy', cost: 10, shippingFee: 0, margin: 3, price: 13, stock: 10, unit: 'sachet' },
            { id: '2', name: 'Century Tuna 155g', category: 'Canned', cost: 30, shippingFee: 2, margin: 8, price: 40, stock: 18, unit: 'can' },
            { id: '3', name: 'Coca-Cola 1.5L Bottle', category: 'Drinks', cost: 60, shippingFee: 5, margin: 12, price: 77, stock: 24, unit: 'bottle' },
            { id: '4', name: 'Jasmine Rice', category: 'Grains', cost: 48, shippingFee: 2, margin: 12, price: 62, stock: 47, unit: 'kg' },
            { id: '5', name: 'Kopiko Brown Coffee', category: 'Drinks', cost: 7, shippingFee: 0, margin: 3, price: 10, stock: 57, unit: 'sachet' },
            { id: '6', name: 'Lucky Me Instant Noodles', category: 'Noodles', cost: 10, shippingFee: 1, margin: 3, price: 14, stock: 40, unit: 'pack' }
        ];

        const DEFAULT_EXPENSES = [
            { id: 'e1', description: 'Ice', amount: 95, date: '2026-12-06' }
        ];

        const DEFAULT_TRANSACTIONS = [
            { id: 'TX-1201', date: '2026-12-06 09:15:00', customer: 'Walk-in Customer', items: 'Jasmine Rice x5, Coca-Cola 1.5L Bottle x2', amount: 464, cogs: 380, cash: 500, change: 36, type: 'Paid' },
            { id: 'TX-1202', date: '2026-12-06 14:10:00', customer: 'Walk-in Customer', items: 'Kopiko Brown Coffee x10', amount: 100, cogs: 70, cash: 100, change: 0, type: 'Paid' },
            { id: 'e1', date: '2026-12-06 12:00:00', customer: 'Store Expense', items: 'Ice', amount: 95, cogs: 0, cash: 95, change: 0, type: 'Expense' }
        ];

        // Daily ledger entries matching the notebook structure (stockPurchase, iceExpense, salary, adjust, remarks)
        const DEFAULT_DAILY_LEDGER = {
            '2026-12-05': { openingBalance: 1000, stockPurchase: 0, iceExpense: 0, salary: 300, adjust: 0, remarks: 'Previous carry-over' },
            '2026-12-06': { openingBalance: null, stockPurchase: 1003, iceExpense: 172, salary: 300, adjust: 0, remarks: '' }
        };

        let products = JSON.parse(localStorage.getItem('ibanez_products')) || JSON.parse(JSON.stringify(DEFAULT_PRODUCTS));
        let expenses = JSON.parse(localStorage.getItem('ibanez_expenses')) || JSON.parse(JSON.stringify(DEFAULT_EXPENSES));
        let transactions = JSON.parse(localStorage.getItem('ibanez_transactions')) || JSON.parse(JSON.stringify(DEFAULT_TRANSACTIONS));
        let dailyLedger = JSON.parse(localStorage.getItem('ibanez_daily_ledger')) || JSON.parse(JSON.stringify(DEFAULT_DAILY_LEDGER));

        let cart = {};

        function saveChangesToVault() {
            localStorage.setItem('ibanez_products', JSON.stringify(products));
            localStorage.setItem('ibanez_expenses', JSON.stringify(expenses));
            localStorage.setItem('ibanez_transactions', JSON.stringify(transactions));
            localStorage.setItem('ibanez_daily_ledger', JSON.stringify(dailyLedger));
            showToast("All changes saved permanently!");
        }

        function openSyncModal() {
            document.getElementById('sync-payload-box').value = JSON.stringify({ products, expenses, transactions, dailyLedger }, null, 2);
            document.getElementById('sync-modal').classList.remove('hidden');
        }
        function closeSyncModal() { document.getElementById('sync-modal').classList.add('hidden'); }
        function copyVaultDataToClipboard() {
            let box = document.getElementById('sync-payload-box');
            box.select();
            navigator.clipboard.writeText(box.value).then(() => showToast("Vault data copied!"));
        }
        function importVaultDataFromBox() {
            try {
                let parsed = JSON.parse(document.getElementById('sync-payload-box').value.trim());
                if (parsed.products) products = parsed.products;
                if (parsed.expenses) expenses = parsed.expenses;
                if (parsed.transactions) transactions = parsed.transactions;
                if (parsed.dailyLedger) dailyLedger = parsed.dailyLedger;
                saveChangesToVault();
                closeSyncModal();
                renderAll();
                showToast("Vault synced!");
            } catch (e) {
                showToast("Invalid vault JSON.");
            }
        }

        function updateLiveDateTime() {
            const now = new Date();
            const dateStr = now.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: '2-digit' });
            const timeStr = now.toTimeString().split(' ')[0];
            const el = document.getElementById('live-date-timestamp');
            if (el) el.textContent = `${dateStr} | ${timeStr}`;
        }
        setInterval(updateLiveDateTime, 1000);

        function togglePasswordVisibility() {
            let passInput = document.getElementById('login-pass');
            let icon = document.getElementById('pass-toggle-icon');
            if (passInput.type === 'password') { passInput.type = 'text'; icon.className = 'fa-solid fa-eye-slash'; }
            else { passInput.type = 'password'; icon.className = 'fa-solid fa-eye'; }
        }

        function performLogin() {
            let role = document.getElementById('login-role').value;
            let pass = document.getElementById('login-pass').value;
            let err = document.getElementById('login-error');
            if (pass === PASSWORDS[role]) {
                currentRole = role;
                document.getElementById('login-modal').classList.add('hidden');
                err.classList.add('hidden');
                document.getElementById('login-pass').value = '';
                document.getElementById('dash-greeting').textContent = role === 'Store Keeper' ? 'Hi, Store Keeper' : 'Hi, Administrator';
                document.getElementById('dash-role-pill').textContent = role;
                renderAll();
                showToast(`Logged in as ${role}`);
            } else { err.classList.remove('hidden'); }
        }

        function logout() { document.getElementById('login-modal').classList.remove('hidden'); }

        function toggleTheme() {
            let root = document.getElementById('html-root');
            let icon = document.getElementById('theme-icon');
            if (root.classList.contains('dark')) { root.classList.remove('dark'); icon.className = "fa-solid fa-moon text-xs"; }
            else { root.classList.add('dark'); icon.className = "fa-solid fa-sun text-xs"; }
        }

        function switchTab(tab) {
            ['dashboard', 'pos', 'dailyrecord', 'transactions', 'inventory', 'expenses', 'utang', 'pl'].forEach(t => {
                const view = document.getElementById('view-' + t);
                const btn = document.getElementById('tab-btn-' + t);
                if (view) view.classList.add('hidden');
                if (btn) btn.className = "nav-btn text-xs font-bold px-3 py-1.5 rounded-xl whitespace-nowrap obsidian-key bg-slate-200 dark:bg-[#12151C] text-slate-600 dark:text-slate-400";
            });
            const activeView = document.getElementById('view-' + tab);
            const activeBtn = document.getElementById('tab-btn-' + tab);
            if (activeView) activeView.classList.remove('hidden');
            if (activeBtn) activeBtn.className = "nav-btn text-xs font-bold px-3 py-1.5 rounded-xl whitespace-nowrap obsidian-key bg-indigo-600 text-white";
            window.scrollTo({ top: 0, behavior: 'smooth' });
            renderAll();
        }

        function openQuickActionModal() { document.getElementById('quick-action-modal').classList.remove('hidden'); }
        function closeQuickActionModal() { document.getElementById('quick-action-modal').classList.add('hidden'); }

        function openLedgerModal(dateStr = null) {
            let targetDate = dateStr || document.getElementById('dailyrecord-date-filter')?.value || new Date().toISOString().split('T')[0];
            let entry = dailyLedger[targetDate] || { stockPurchase: 0, iceExpense: 0, salary: DAILY_SALARY_RATE, adjust: 0, remarks: '' };
            document.getElementById('le-date').value = targetDate;
            document.getElementById('le-stock-purchase').value = entry.stockPurchase || 0;
            document.getElementById('le-ice-expense').value = entry.iceExpense || 0;
            document.getElementById('le-salary').value = entry.salary !== undefined ? entry.salary : DAILY_SALARY_RATE;
            document.getElementById('le-adjust').value = entry.adjust || 0;
            document.getElementById('le-remarks').value = entry.remarks || '';
            document.getElementById('ledger-entry-modal').classList.remove('hidden');
        }

        function closeLedgerModal() { document.getElementById('ledger-entry-modal').classList.add('hidden'); }

        function saveLedgerEntry() {
            let d = document.getElementById('le-date').value;
            if (!d) return;
            dailyLedger[d] = {
                openingBalance: dailyLedger[d]?.openingBalance ?? null,
                stockPurchase: parseFloat(document.getElementById('le-stock-purchase').value) || 0,
                iceExpense: parseFloat(document.getElementById('le-ice-expense').value) || 0,
                salary: parseFloat(document.getElementById('le-salary').value) || 0,
                adjust: parseFloat(document.getElementById('le-adjust').value) || 0,
                remarks: document.getElementById('le-remarks').value.trim()
            };
            closeLedgerModal();
            saveChangesToVault();
            renderAll();
            showToast(`Ledger updated for ${d}`);
        }

        function clearDailyRecordFilter() {
            let filterInput = document.getElementById('dailyrecord-date-filter');
            if (filterInput) filterInput.value = '';
            renderDailyRecord();
        }

        function buildChronologicalLedgerRows() {
            let salesTransactions = transactions.filter(t => t.type !== 'Expense');
            let salesByDate = {};
            salesTransactions.forEach(t => {
                let d = t.date ? t.date.split(' ')[0] : new Date().toISOString().split('T')[0];
                if (!salesByDate[d]) salesByDate[d] = { total: 0, count: 0, items: [] };
                salesByDate[d].total += (t.amount || 0);
                salesByDate[d].count += 1;
                salesByDate[d].items.push(t);
            });

            let allDatesSet = new Set([
                ...Object.keys(salesByDate),
                ...Object.keys(dailyLedger)
            ]);
            let sortedAsc = Array.from(allDatesSet).sort((a, b) => a.localeCompare(b));

            let runningBal = 0;
            let rowsAsc = sortedAsc.map(d => {
                let saleInfo = salesByDate[d] || { total: 0, count: 0, items: [] };
                let entry = dailyLedger[d] || { openingBalance: null, stockPurchase: 0, iceExpense: 0, salary: DAILY_SALARY_RATE, adjust: 0, remarks: '' };
                if (entry.openingBalance !== null && entry.openingBalance !== undefined) {
                    runningBal = entry.openingBalance;
                }
                let salaryAmt = entry.salary !== undefined ? entry.salary : DAILY_SALARY_RATE;
                let stockPurch = entry.stockPurchase || 0;
                let iceExp = entry.iceExpense || 0;
                let adjustAmt = entry.adjust || 0;

                runningBal = runningBal + saleInfo.total - stockPurch - iceExp - salaryAmt + adjustAmt;

                return {
                    date: d,
                    sales: saleInfo.total,
                    count: saleInfo.count,
                    items: saleInfo.items,
                    stockPurchase: stockPurch,
                    iceExpense: iceExp,
                    salary: salaryAmt,
                    adjust: adjustAmt,
                    runningBalance: runningBal,
                    remarks: entry.remarks || ''
                };
            });

            return rowsAsc;
        }

        function renderDailyRecord() {
            let salesTransactions = transactions.filter(t => t.type !== 'Expense');
            let totalOverall = salesTransactions.reduce((sum, t) => sum + (t.amount || 0), 0);
            document.getElementById('dailyrecord-overall-total').textContent = '₱' + totalOverall.toLocaleString();

            let rowsAsc = buildChronologicalLedgerRows();
            let latestBal = rowsAsc.length > 0 ? rowsAsc[rowsAsc.length - 1].runningBalance : 0;
            document.getElementById('dailyrecord-running-balance').textContent = '₱' + latestBal.toLocaleString();

            let tbody = document.getElementById('notebook-sheet-body');
            let rowsDesc = [...rowsAsc].reverse();
            tbody.innerHTML = rowsDesc.map(r => {
                let adjColor = r.adjust < 0 ? 'text-rose-400' : (r.adjust > 0 ? 'text-emerald-400' : 'text-slate-400');
                let adjText = r.adjust > 0 ? `+₱${r.adjust.toLocaleString()}` : (r.adjust < 0 ? `-₱${Math.abs(r.adjust).toLocaleString()}` : '₱0');
                return `
                    <tr class="hover:bg-slate-100/60 dark:hover:bg-[#12151C]/60">
                        <td class="py-2 px-1.5 font-bold whitespace-nowrap">${r.date}</td>
                        <td class="py-2 px-1.5 text-right font-bold text-emerald-400 whitespace-nowrap">₱${r.sales.toLocaleString()}</td>
                        <td class="py-2 px-1.5 text-right text-amber-400 whitespace-nowrap">₱${r.stockPurchase.toLocaleString()}</td>
                        <td class="py-2 px-1.5 text-right text-rose-400 whitespace-nowrap">₱${r.iceExpense.toLocaleString()}</td>
                        <td class="py-2 px-1.5 text-right text-indigo-300 font-bold whitespace-nowrap">₱${r.salary.toLocaleString()}</td>
                        <td class="py-2 px-1.5 text-right font-bold ${adjColor} whitespace-nowrap">${adjText}</td>
                        <td class="py-2 px-1.5 text-right font-black text-indigo-400 whitespace-nowrap">₱${r.runningBalance.toLocaleString()}</td>
                        <td class="py-2 px-1.5 text-slate-400 max-w-[140px] truncate" title="${r.remarks}">${r.remarks || '—'}</td>
                        <td class="py-2 px-1.5 text-center">
                            <button onclick="openLedgerModal('${r.date}')" class="bg-indigo-500/15 text-indigo-400 px-2 py-0.5 rounded-lg text-[10px] font-bold obsidian-key">Edit</button>
                        </td>
                    </tr>`;
            }).join('') || `<tr><td colspan="9" class="py-4 text-center text-slate-400">No ledger rows yet.</td></tr>`;

            let filterDate = document.getElementById('dailyrecord-date-filter')?.value || '';
            let filteredRows = filterDate ? rowsDesc.filter(r => r.date === filterDate) : rowsDesc;
            let list = document.getElementById('dailyrecord-list');

            if (filteredRows.length === 0) {
                list.innerHTML = '<p class="text-xs text-slate-400 py-3 text-center">No transaction records found for this date.</p>';
                return;
            }

            list.innerHTML = filteredRows.map(record => {
                let formattedDate = record.date;
                try {
                    let parsedDate = new Date(record.date + 'T00:00:00');
                    if (!isNaN(parsedDate)) {
                        formattedDate = parsedDate.toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: '2-digit' });
                    }
                } catch(e) {}

                let salesHtml = record.items.length > 0
                    ? record.items.map((tx, idx) => `
                        <div class="flex justify-between items-center bg-white dark:bg-obsidianCard p-2 rounded-xl border border-slate-200 dark:border-obsidianBorder/40">
                            <div>
                                <span class="font-bold text-indigo-300 block"><span class="text-slate-400 font-mono mr-1">#${idx + 1}</span> ${tx.customer} <span class="text-slate-400 font-normal">(${tx.type})</span></span>
                                <span class="text-slate-400">${tx.items}</span>
                            </div>
                            <span class="font-black text-emerald-400">₱${(tx.amount || 0).toLocaleString()}</span>
                        </div>`).join('')
                    : `<p class="text-[10px] text-slate-400 italic">No individual POS sales logged on this date.</p>`;

                return `
                    <div class="p-3.5 bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl space-y-2 obsidian-key text-left">
                        <div class="flex justify-between items-center">
                            <span class="font-black text-xs text-indigo-400"><i class="fa-regular fa-calendar mr-1"></i> ${formattedDate} (${record.count} txns)</span>
                            <span class="font-black text-emerald-400 text-sm">₱${record.sales.toLocaleString()}</span>
                        </div>
                        <div class="flex flex-wrap gap-2 text-[10px] text-slate-400">
                            <span>Stock: <strong class="text-amber-400">₱${record.stockPurchase}</strong></span>
                            <span>•</span>
                            <span>Ice/Exp: <strong class="text-rose-400">₱${record.iceExpense}</strong></span>
                            <span>•</span>
                            <span>Salary: <strong class="text-indigo-300">₱${record.salary}</strong></span>
                            <span>•</span>
                            <span>Running Bal: <strong class="text-indigo-400">₱${record.runningBalance.toLocaleString()}</strong></span>
                        </div>
                        <div class="space-y-1.5 pt-1.5 border-t border-slate-200 dark:border-obsidianBorder/60 text-[10px]">
                            ${salesHtml}
                        </div>
                    </div>`;
            }).join('');
        }

        function renderPOSGrid() {
            let q = (document.getElementById('pos-search')?.value || '').toLowerCase();
            let filtered = products.filter(p => !q || p.name.toLowerCase().includes(q)).sort((a, b) => a.name.localeCompare(b.name));
            document.getElementById('pos-products-grid').innerHTML = filtered.map(p => {
                let cartQty = cart[p.id] ? cart[p.id].qty : 0;
                return `
                    <div onclick="addToCart('${p.id}')" class="p-2.5 bg-white dark:bg-obsidianCard border-2 ${cartQty > 0 ? 'border-indigo-500' : 'border-slate-300 dark:border-obsidianBorder'} rounded-2xl cursor-pointer relative space-y-1 obsidian-key text-left">
                        ${cartQty > 0 ? `<div class="absolute top-2 right-2 w-4 h-4 rounded-full bg-indigo-600 text-white font-black text-[9px] flex items-center justify-center">${cartQty}</div>` : ''}
                        <h4 class="font-bold text-[11px] pr-2 leading-snug truncate">${p.name}</h4>
                        <div class="text-emerald-400 font-bold text-xs">₱${p.price.toLocaleString()}</div>
                        <p class="text-[9px] text-slate-400">${p.stock} ${p.unit}</p>
                    </div>`;
            }).join('');
        }

        function addToCart(id) {
            let p = products.find(prod => prod.id === id);
            if (!p) return;
            if (!cart[id]) cart[id] = { name: p.name, price: p.price, cost: p.cost + (p.shippingFee || 0), qty: 1 };
            else cart[id].qty += 1;
            renderPOSGrid(); renderCart();
        }

        function changeQty(id, delta) {
            if (cart[id]) { cart[id].qty += delta; if (cart[id].qty <= 0) delete cart[id]; }
            renderPOSGrid(); renderCart();
        }

        function clearCart() { cart = {}; renderPOSGrid(); renderCart(); }

        function renderCart() {
            let list = document.getElementById('pos-cart-list');
            let keys = Object.keys(cart);
            let total = 0, count = 0;
            if (keys.length === 0) {
                list.innerHTML = '<p class="text-xs text-slate-400 text-center w-full my-auto">No items in cart yet.</p>';
                document.getElementById('pos-total-display').textContent = '₱0';
                document.getElementById('pos-cart-badge').textContent = '0';
                return;
            }
            list.innerHTML = keys.map(id => {
                let item = cart[id];
                let sub = item.price * item.qty;
                total += sub; count += item.qty;
                return `
                    <div class="flex-shrink-0 bg-slate-100 dark:bg-[#12151C] border-2 border-indigo-500/30 rounded-xl px-2.5 py-1 flex items-center gap-2 text-xs obsidian-key">
                        <div>
                            <span class="font-extrabold text-xs block whitespace-nowrap max-w-[110px] truncate">${item.name}</span>
                            <span class="text-[10px] text-emerald-400 font-bold block">₱${sub}</span>
                        </div>
                        <div class="flex items-center gap-1 bg-white dark:bg-obsidianCard px-1.5 py-0.5 rounded-lg border border-slate-300 dark:border-obsidianBorder">
                            <button onclick="changeQty('${id}', -1)" class="text-indigo-400 font-black text-xs px-1">-</button>
                            <span class="font-black text-xs">${item.qty}</span>
                            <button onclick="changeQty('${id}', 1)" class="text-indigo-400 font-black text-xs px-1">+</button>
                        </div>
                    </div>`;
            }).join('');
            document.getElementById('pos-total-display').textContent = '₱' + total.toLocaleString();
            document.getElementById('pos-cart-badge').textContent = count.toString();
        }

        function checkout(type) {
            let keys = Object.keys(cart);
            if (keys.length === 0) return;
            let total = 0, totalCogs = 0;
            keys.forEach(k => {
                let prod = products.find(p => p.id === k);
                if (prod) {
                    total += prod.price * cart[k].qty;
                    totalCogs += (prod.cost + (prod.shippingFee || 0)) * cart[k].qty;
                    prod.stock = Math.max(0, prod.stock - cart[k].qty);
                }
            });
            let customer = document.getElementById('pos-customer-input').value.trim() || 'Walk-in Customer';
            let itemSummary = keys.map(k => `${cart[k].name} x${cart[k].qty}`).join(', ');
            let txId = 'TX-' + Math.floor(1000 + Math.random() * 9000);
            let now = new Date();
            let dateStr = now.toISOString().split('T')[0];
            let fullDate = dateStr + ' ' + now.toTimeString().split(' ')[0];

            if (!dailyLedger[dateStr]) {
                dailyLedger[dateStr] = { openingBalance: null, stockPurchase: 0, iceExpense: 0, salary: DAILY_SALARY_RATE, adjust: 0, remarks: '' };
            }

            transactions.unshift({ id: txId, date: fullDate, customer, items: itemSummary, amount: total, cogs: totalCogs, cash: total, change: 0, type });
            openReceiptModal(txId, customer, itemSummary, total, total, 0, type, fullDate);
            clearCart();
            saveChangesToVault();
            renderAll();
        }

        function openReceiptModal(id, customer, itemsStr, total, cash, change, type, dateStr) {
            document.getElementById('rcpt-id').textContent = id;
            document.getElementById('rcpt-date').textContent = dateStr;
            document.getElementById('rcpt-customer').textContent = customer;
            document.getElementById('rcpt-type').textContent = type === 'Paid' ? 'Paid Cash' : type;
            document.getElementById('rcpt-total').textContent = '₱' + total.toLocaleString();
            document.getElementById('rcpt-cash').textContent = '₱' + cash.toLocaleString();
            document.getElementById('rcpt-change').textContent = '₱' + change.toLocaleString();
            document.getElementById('rcpt-items-breakdown').innerHTML = itemsStr.split(', ').map(s => `<div class="py-1 border-b border-slate-200 dark:border-obsidianBorder/50 font-bold">${s}</div>`).join('');
            document.getElementById('receipt-modal').classList.remove('hidden');
        }

        function saveReceiptToGallery() {
            html2canvas(document.getElementById('receipt-card-content'), { scale: 2 }).then(canvas => {
                let link = document.createElement('a');
                link.href = canvas.toDataURL('image/png');
                link.download = `Receipt-IbanezStore.png`;
                link.click();
                showToast("Receipt saved!");
            });
        }

        function closeReceiptModal() { document.getElementById('receipt-modal').classList.add('hidden'); }

        function showToast(msg) {
            const toast = document.getElementById('top-toast');
            document.getElementById('top-toast-msg').textContent = msg;
            toast.classList.remove('hidden');
            setTimeout(() => toast.classList.add('hidden'), 2800);
        }

        function renderDashboard() {
            let todayStr = new Date().toISOString().split('T')[0];
            let todaySales = transactions.filter(t => t.date.startsWith(todayStr) && t.type !== 'Expense');
            let rev = todaySales.reduce((s, t) => s + t.amount, 0);
            let cogs = todaySales.reduce((s, t) => s + (t.cogs || 0), 0);
            let grossProfit = rev - cogs;
            let todayExp = expenses.filter(e => e.date === todayStr).reduce((s, e) => s + e.amount, 0);
            let todaySalary = (dailyLedger[todayStr]?.salary !== undefined) ? dailyLedger[todayStr].salary : DAILY_SALARY_RATE;
            let totalCostsAndSalary = todayExp + todaySalary;
            let netWinLoss = grossProfit - totalCostsAndSalary;

            document.getElementById('dash-today-sales').textContent = '₱' + rev.toLocaleString();
            document.getElementById('dash-today-count').textContent = `${todaySales.length} sales`;
            document.getElementById('dash-revenue').textContent = '₱' + rev.toLocaleString();
            document.getElementById('dash-expenses').textContent = '₱' + totalCostsAndSalary.toLocaleString();
            document.getElementById('dash-profit').textContent = '₱' + grossProfit.toLocaleString();
            document.getElementById('dash-profit-pct').textContent = `(${rev > 0 ? ((grossProfit / rev) * 100).toFixed(1) : '0.0'}%)`;

            let netEl = document.getElementById('dash-net-winloss');
            netEl.textContent = (netWinLoss >= 0 ? '₱' : '-₱') + Math.abs(netWinLoss).toLocaleString();
            netEl.className = netWinLoss < 0 ? "text-xl font-black text-rose-500" : "text-xl font-black text-emerald-400";

            document.getElementById('dash-recent-list').innerHTML = salesTransactionsOrAll().slice(0, 3).map(t => `
                <div class="p-3 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl flex justify-between items-center obsidian-key">
                    <div>
                        <h4 class="font-bold text-xs">${t.date} | ${t.customer}</h4>
                        <p class="text-[10px] text-slate-400">${t.items}</p>
                    </div>
                    <span class="font-black text-xs text-emerald-400">₱${t.amount.toLocaleString()}</span>
                </div>`).join('') || '<p class="text-xs text-slate-400 text-center">No sales yet.</p>';
        }

        function salesTransactionsOrAll() {
            return transactions.filter(t => t.type !== 'Expense');
        }

        function renderTransactions() {
            document.getElementById('full-transactions-list').innerHTML = transactions.map(t => `
                <div class="p-3.5 bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-3xl flex justify-between items-start obsidian-key">
                    <div>
                        <h4 class="font-extrabold text-xs">${t.date} | ${t.customer}</h4>
                        <p class="text-[11px] text-slate-400">${t.items}</p>
                    </div>
                    <div class="text-right">
                        <span class="font-black text-sm ${t.type === 'Expense' ? 'text-rose-500' : 'text-emerald-400'}">₱${t.amount.toLocaleString()}</span>
                        <span class="block text-[9px] font-bold text-slate-400">${t.type}</span>
                    </div>
                </div>`).join('');
        }

        function renderInventory() {
            document.getElementById('inventory-list').innerHTML = products.map((p, idx) => `
                <div class="p-3 bg-slate-100 dark:bg-[#12151C] border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl flex justify-between items-center text-xs obsidian-key">
                    <div>
                        <span class="font-bold text-indigo-400">${idx + 1}. ${p.name}</span>
                        <p class="text-[10px] text-slate-400">${p.stock} ${p.unit} • Cost: ₱${p.cost + (p.shippingFee || 0)}</p>
                    </div>
                    <span class="font-black text-emerald-400 text-sm">₱${p.price}</span>
                </div>`).join('');
        }

        function renderExpenses() {
            let total = expenses.reduce((s, e) => s + e.amount, 0);
            document.getElementById('total-expenses-display').textContent = '₱' + total.toLocaleString();
            document.getElementById('expenses-list-container').innerHTML = expenses.map(e => `
                <div class="p-3 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl flex justify-between items-center text-xs obsidian-key">
                    <div><span class="font-bold">${e.description}</span><p class="text-[9px] text-slate-400">${e.date}</p></div>
                    <span class="font-black text-rose-500">₱${e.amount}</span>
                </div>`).join('');
        }

        function renderUtang() {
            let utangs = transactions.filter(t => t.type === 'Utang');
            let sum = utangs.reduce((s, t) => s + t.amount, 0);
            document.getElementById('total-utang-display').textContent = '₱' + sum.toLocaleString();
            document.getElementById('utang-list-container').innerHTML = utangs.map(u => `
                <div class="p-3 bg-white dark:bg-obsidianCard border-2 border-slate-300 dark:border-obsidianBorder rounded-2xl flex justify-between items-center text-xs obsidian-key">
                    <div><span class="font-bold text-indigo-400">${u.customer}</span><p class="text-[10px] text-slate-400">${u.items}</p></div>
                    <span class="font-black text-amber-400">₱${u.amount}</span>
                </div>`).join('') || '<p class="text-xs text-slate-400 text-center">No active utang.</p>';
        }

        function renderPLReport() {
            let rowsAsc = buildChronologicalLedgerRows();
            let totalSales = rowsAsc.reduce((s, r) => s + r.sales, 0);
            let totalCogs = salesTransactionsOrAll().reduce((s, t) => s + (t.cogs || 0), 0);
            let grossProfit = totalSales - totalCogs;
            let totalSalary = rowsAsc.reduce((s, r) => s + r.salary, 0);
            let totalIceExp = rowsAsc.reduce((s, r) => s + r.iceExpense, 0);
            let net = grossProfit - totalSalary - totalIceExp;

            document.getElementById('pl-monthly-profit').textContent = '₱' + grossProfit.toLocaleString();
            let netEl = document.getElementById('pl-monthly-net');
            netEl.textContent = (net >= 0 ? '₱' : '-₱') + Math.abs(net).toLocaleString();
            netEl.className = net < 0 ? "text-lg font-black text-rose-500" : "text-lg font-black text-indigo-400";
        }

        function renderAll() {
            updateLiveDateTime();
            renderPOSGrid();
            renderCart();
            renderDailyRecord();
            renderTransactions();
            renderInventory();
            renderExpenses();
            renderUtang();
            renderDashboard();
            renderPLReport();
        }

        window.onload = renderAll;
    </script>
</body>
</html>
"""

class StoreHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass

def run_server():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", PORT), StoreHandler) as httpd:
        httpd.serve_forever()

if __name__ == '__main__':
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    webbrowser.open(f"http://127.0.0.1:{PORT}")
    print("\n=======================================================")
    print(f"  Ibañez Vault Store App is running!")
    print(f"  Local Device Link : http://127.0.0.1:{PORT}")
    print(f"  Any Phone/Device Link: http://{LOCAL_IP}:{PORT}")
    print("=======================================================\n")
    try:
        while True:
            threading.Event().wait(1)
    except KeyboardInterrupt:
        pass
