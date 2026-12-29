import { describe, expect, getFixture, test } from '@odoo/hoot';
import { click, edit, press, queryAll, queryFirst } from '@odoo/hoot-dom';
import { animationFrame } from '@odoo/hoot-mock';
import { Component, xml } from '@odoo/owl';
import { mockService, mountWithCleanup, onRpc } from '@web/../tests/web_test_helpers';
import { defineMailModels } from '@mail/../tests/mail_test_helpers';

import { AttachmentCard } from '@muk_ai/core/attachment/attachment_card';
import { AIChat } from '@muk_ai/chat/chat';
import { ChatComposer } from '@muk_ai/chat/composer/chat_composer';
import { ChatSidebar } from '@muk_ai/chat/sidebar/chat_sidebar';
import { ChatWindow } from '@muk_ai/chat/window/chat_window';

describe.current.tags('efactusv_ai_chat_theme');
defineMailModels();

// Enough to show every control of the composer: tools, both pills and the usage meter.
const SESSION = {
    id: 7,
    name: 'Invoices',
    state: 'done',
    create_date: '2026-04-20 10:00:00',
    iteration_count: 1,
    last_input_tokens: 48000,
    context_window: 1050000,
    total_input_tokens: 48210,
    total_output_tokens: 3120,
    total_cost: 0,
    effective_approval_mode: 'ask',
    override_approval_mode: false,
    reasoning_effort_options: ['low', 'high'],
    pending_user_messages: [],
    tool_sources: [{ key: 'odoo', section: 'Tools', label: 'Odoo', enabled: true }],
    events: [{ event_id: 1, kind: 'text', content: 'Hello' }],
};
const NUMBER = `DTE-03-${'0123456789'.repeat(5)}-FINAL`;
const TARGETS = [{ id: 7, display_name: NUMBER }];
const PREVIEWS = {
    update: {
        title: 'Update 1 invoice',
        targets: TARGETS,
        changes: [
            {
                field: 'l10n_sv_control_number_of_the_related_document',
                label: 'Control number',
                to: NUMBER,
            },
        ],
    },
    delete: { title: 'Delete 1 invoice', targets: TARGETS },
    call: {
        title: 'Run a method',
        method: 'action_l10n_sv_send_the_electronic_document',
        targets: TARGETS,
    },
    create: {
        title: `Create ${NUMBER}`,
        properties: [{ field: 'name', label: 'Name', value: NUMBER }],
    },
};

// From a laptop zoomed to 200 % to a phone on its side with the bars of its browser.
const HEIGHTS = [450, 390, 352, 320, 256];
// What each chat leaves around it: the bar of Odoo, or the margins of the window.
const SURFACES = {
    chat: { mount: mountChat, around: 46, columns: [800, 480, 360, 290, 254, 202, 194] },
    window: { mount: mountWindow, around: 80, columns: [0] },
};
const DRAFTS = { files: [0, 1, 3, 8], lines: [1, 4, 12] };
const ACTIONS = {
    send: { method: 'send_message', status: 'done', ...DRAFTS },
    queue: { method: 'enqueue_message', status: 'running', ...DRAFTS },
    stop: { method: 'action_stop', status: 'running', files: [0], lines: [0] },
};

function mockChat(values = {}) {
    const session = { ...SESSION, ...values };
    onRpc('muk_ai.session', 'search_read', () => [session]);
    onRpc('muk_ai.session', 'read', ({ args }) => [{ ...session, id: args[0][0] }]);
    onRpc('muk_ai.session', 'get_snapshot', () => session);
    onRpc('muk_ai.agent', 'search_read', () => []);
    onRpc('muk_ai.space', 'fetch_spaces', () => []);
    onRpc('muk_ai.space', 'fetch_general_domain', () => []);
    mockService('muk_ai.chat_window', {
        state: { windows: [] },
        open: () => {},
        close: () => {},
        toggleMinimized: () => {},
        activeSessionId: null,
    });
    mockService('bus_service', {
        addChannel() {},
        deleteChannel() {},
        subscribe() {},
        unsubscribe() {},
    });
}

async function mountWindow() {
    return mountWithCleanup(ChatWindow, {
        props: {
            sessionId: 7,
            minimized: false,
            onClose: () => expect.step('close'),
            onToggleMinimized: () => expect.step('toggle'),
        },
    });
}

async function mountChat() {
    const chat = await mountWithCleanup(AIChat, { props: {} });
    // Without the styles of the theme every measure below would be meaningless.
    const styles = getComputedStyle(queryFirst('.mk_chat'));
    expect(styles.getPropertyValue('--ef-hit')).not.toBe('');
    return chat;
}

/** Fill the composer. A running chat queues what is written and, without it, stops. */
async function write(chat, { files = 0, lines = 0, status = 'done' }) {
    const list = (length, build) => Array.from({ length }, (_, index) => build(index + 1));
    Object.assign(chat.session.state, {
        status,
        input: list(lines, (index) => `Line ${index}`).join('\n'),
        pendingAttachments: list(files, (id) => ({
            id,
            filename: `data${id}.csv`,
            mimetype: 'text/csv',
            size: 7,
        })),
    });
    await animationFrame();
}

/** Give the conversation a width, as the sidebar and the artifacts panel do. */
function setColumn(width) {
    const main = queryFirst('.mk_main');
    main.style.cssText = `flex: 0 0 ${width}px !important; min-width: 0`;
}

/** Give a chat every size it may get, from the largest to the smallest. */
function* sizes(surface, heights = HEIGHTS) {
    const { columns, around } = SURFACES[surface];
    for (const width of columns.filter((column) => column <= window.innerWidth)) {
        for (const height of heights.filter((item) => item <= window.innerHeight)) {
            if (width) {
                setColumn(width);
            }
            const { style } = queryFirst(`.mk_${surface}`);
            style.setProperty('height', `${height - around}px`, 'important');
            yield `${width || 'window'} x ${height}`;
        }
    }
}

/** Scroll to an element as a person can: only in the areas that offer it. */
function reach(element) {
    for (let area = element.parentElement; area; area = area.parentElement) {
        if (/auto|scroll/.test(getComputedStyle(area).overflowY)) {
            const inner = element.getBoundingClientRect();
            const outer = area.getBoundingClientRect();
            area.scrollTop += (inner.top + inner.bottom - outer.top - outer.bottom) / 2;
        }
    }
}

/** Return what a click at the centre of a control lands on. */
function hit(control) {
    const { x, y, width, height } = control.getBoundingClientRect();
    return document
        .elementsFromPoint(x + width / 2, y + height / 2)
        .find((element) => getFixture().contains(element));
}

function isInside(element, container) {
    const inner = element.getBoundingClientRect();
    const outer = container.getBoundingClientRect();
    return (
        inner.left >= outer.left &&
        inner.right <= outer.right &&
        inner.top >= outer.top &&
        inner.bottom <= outer.bottom
    );
}

function isOverlapping(element, other) {
    const one = element.getBoundingClientRect();
    const two = other.getBoundingClientRect();
    const width = Math.min(one.right, two.right) - Math.max(one.left, two.left);
    const height = Math.min(one.bottom, two.bottom) - Math.max(one.top, two.top);
    return width > 0.5 && height > 0.5;
}

/** List the controls that are covered, overlap another or stick out of their frame. */
function composerFaults(composer, frame = composer) {
    const nameOf = (control) => control.className.match(/mk_\w+/g).pop();
    const controls = [
        ...composer.querySelectorAll('button:not(:disabled), label:not(.mk_attach_disabled)'),
    ];
    return controls.flatMap((control, index) => [
        ...(control.contains(hit(control)) ? [] : [`${nameOf(control)} gets no click`]),
        ...(isInside(control, frame) ? [] : [`${nameOf(control)} sticks out`]),
        ...controls
            .slice(index + 1)
            .filter((other) => isOverlapping(control, other))
            .map((other) => `${nameOf(control)} overlaps ${nameOf(other)}`),
    ]);
}

/** List the elements of a card, itself included, that hide part of their content. */
function cutOff(card) {
    return [card, ...card.querySelectorAll('*')]
        .filter((element) => getComputedStyle(element).overflowX !== 'visible')
        .filter((element) => element.clientWidth > 1) // a head only for screen readers
        .filter((element) => element.scrollWidth > element.clientWidth)
        .map((element) => `${element.tagName} ${element.className}`);
}

test('the window actions sit beside the header, not inside it', async () => {
    mockChat();
    await mountWindow();
    expect('.mk_window_header .mk_window_btn').toHaveCount(0);
    expect('.mk_window > .mk_window_actions > .mk_window_btn[role=button]').toHaveCount(3);
    expect('.mk_window_header').toHaveAttribute('aria-expanded', 'true');
});

test('Enter and Space run a window action exactly once, other keys do nothing', async () => {
    mockChat();
    await mountWindow();
    queryFirst('.mk_window_btn:eq(1)').focus();
    await press('ArrowRight');
    await animationFrame();
    expect.verifySteps([]);
    await press('Enter');
    await animationFrame();
    expect.verifySteps(['toggle']);
    queryFirst('.mk_window_btn:eq(2)').focus();
    await press(' ');
    await animationFrame();
    expect.verifySteps(['close']);
});

test('a chat opens from the keyboard and names the current one', async () => {
    const create_date = new Date().toISOString().slice(0, 19).replace('T', ' ');
    await mountWithCleanup(ChatSidebar, {
        props: {
            sessions: [
                { id: 1, name: 'Uno', state: 'done', create_date },
                { id: 2, name: 'Dos', state: 'done', create_date },
            ],
            activeSessionId: 1,
            onNew: () => {},
            onSelect: (id) => expect.step(id),
            onRename: () => {},
            onDelete: () => {},
        },
    });
    expect('.mk_sidebar_name[aria-current=page]').toHaveText('Uno');
    queryFirst('.mk_sidebar_name:contains(Dos)').focus();
    await press('Enter');
    expect.verifySteps([2]);
});

test('an attachment opens from the keyboard, its buttons keep their own action', async () => {
    await mountWithCleanup(AttachmentCard, {
        props: {
            attachment: { id: 7, filename: 'a.csv', mimetype: 'text/csv', size: 3 },
            removable: true,
            onOpen: () => expect.step('open'),
            onRemove: () => expect.step('remove'),
        },
    });
    queryFirst('.mk_att_card').focus();
    await press('Enter');
    expect.verifySteps(['open']);
    queryFirst('.mk_att_card_remove').focus();
    await press('Enter');
    expect.verifySteps(['remove']);
});

test('the text box points at the active slash command', async () => {
    class Parent extends Component {
        static components = { ChatComposer };
        static props = {};
        static template = xml`
            <ChatComposer value="'/'" placeholder="''" onInput="() => {}" onSend="() => {}"/>
        `;
    }
    await mountWithCleanup(Parent);
    await click('.mk_composer textarea');
    await animationFrame();
    const active = () =>
        document.getElementById(
            queryFirst('.mk_composer textarea').getAttribute('aria-activedescendant'),
        );
    const first = active();
    expect(first).toHaveAttribute('aria-selected', 'true');
    await press('ArrowDown');
    await animationFrame();
    expect(active()).not.toBe(first);
    expect(active()).toHaveAttribute('aria-selected', 'true');
    expect('.mk_slash_popover [aria-selected=true]').toHaveCount(1);
});

test('every control of the composer gets its click in any column', async () => {
    mockChat();
    onRpc('muk_ai.session', 'send_message', ({ args }) => {
        expect.step(args[1]);
        return { ...SESSION, state: 'running' };
    });
    await mountChat();
    await click('.mk_composer textarea');
    await edit('Send this');
    await animationFrame();
    for (const name of ['tools_toggle', 'approval_pill', 'session_pill', 'usage_meter']) {
        expect(queryFirst(`.mk_composer .mk_${name}`)).not.toBe(null);
    }
    const faults = {};
    for (let width = 190; width <= Math.min(900, window.innerWidth); width++) {
        setColumn(width);
        for (const fault of composerFaults(queryFirst('.mk_composer'))) {
            faults[fault] = { from: width, ...faults[fault], to: width };
        }
    }
    expect(faults).toEqual({});
    setColumn(194);
    await click(hit(queryFirst('.mk_send')));
    await animationFrame();
    expect.verifySteps(['Send this']);
});

test('every control of the floating composer gets its click', async () => {
    mockChat();
    await mountWindow();
    await click('.mk_composer textarea');
    await edit('Send this');
    await animationFrame();
    expect(composerFaults(queryFirst('.mk_composer'))).toEqual([]);
});

test('the loading notice of Odoo leaves the centre of Send free in a window', async () => {
    mockChat();
    await mountWindow();
    const notice = document.createElement('span');
    notice.className = 'o_loading_indicator';
    notice.textContent = 'Loading';
    getFixture().append(notice);
    const covered = [];
    for (const size of sizes('window', [window.innerHeight, ...HEIGHTS])) {
        // The window rests on the bottom edge of the screen, as the notice does.
        const { bottom } = queryFirst('.mk_window').getBoundingClientRect();
        const { y, height } = queryFirst('.mk_send').getBoundingClientRect();
        if (bottom - (y + height / 2) <= notice.offsetHeight) {
            covered.push(size);
        }
    }
    expect(notice.offsetHeight).toBeGreaterThan(20);
    expect(covered).toEqual([]);
});

for (const surface of Object.keys(SURFACES)) {
    for (const [action, { method, status, files, lines }] of Object.entries(ACTIONS)) {
        test(`every action stays in reach in a low ${surface}: ${action}`, async () => {
            mockChat();
            onRpc('muk_ai.session', method, () => {
                expect.step(method);
                return SESSION;
            });
            const chat = await SURFACES[surface].mount();
            const faults = {};
            for (const file of files) {
                for (const line of lines) {
                    await write(chat, { status, files: file, lines: line });
                    const kind = queryFirst('.mk_send').className.match(/mk_(queue|stop)|$/);
                    expect(kind[1] || 'send').toBe(action);
                    for (const size of sizes(surface)) {
                        const frame = queryFirst(`.mk_${surface}`);
                        for (const fault of composerFaults(queryFirst('.mk_composer_row'), frame)) {
                            faults[fault] = `${size}, ${file} files, ${line} lines`;
                        }
                    }
                }
            }
            expect(faults).toEqual({});
            await click(hit(queryFirst('.mk_send')));
            await animationFrame();
            expect.verifySteps([method]);
        });
    }

    test(`every file and the text stay in reach in a low ${surface}`, async () => {
        mockChat();
        await write(await SURFACES[surface].mount(), { files: 8, lines: 12 });
        const lost = {};
        for (const size of sizes(surface)) {
            for (const control of queryAll('.mk_att_card_remove, .mk_composer textarea')) {
                reach(control);
                if (!control.contains(hit(control))) {
                    lost[control.className] = size;
                }
            }
        }
        expect('.mk_att_card_remove').toHaveCount(8);
        expect(lost).toEqual({});
        expect('.mk_composer textarea').toHaveStyle({ overflowY: 'auto' });
    });

    test(`the keyboard never moves the header of a low ${surface}`, async () => {
        mockChat();
        await write(await SURFACES[surface].mount(), { files: 3, lines: 4 });
        const header = queryFirst('.mk_main_header, .mk_window_header');
        const moved = {};
        for (const size of sizes(surface)) {
            const start = header.getBoundingClientRect().top;
            for (const control of queryAll('.mk_composer :is(button, textarea)')) {
                control.focus();
                if (header.getBoundingClientRect().top !== start) {
                    moved[control.className] = size;
                }
            }
        }
        expect(moved).toEqual({});
    });

    test(`the jump button covers no control of a low ${surface}`, async () => {
        mockChat({
            events: Array.from({ length: 40 }, (_, index) => ({
                event_id: index + 1,
                kind: index % 2 ? 'text' : 'user_message',
                content: `Message ${index + 1}`,
            })),
        });
        const chat = await SURFACES[surface].mount();
        queryFirst('.mk_messages').scrollTop = 0;
        await animationFrame();
        await write(chat, { files: 3, lines: 4 });
        const jump = queryFirst('.mk_scroll_bottom');
        expect(jump).not.toBe(null);
        // It may float over the messages, which scroll below it, but over nothing else.
        const controls = queryAll(`.mk_${surface} :is(button, .mk_window_btn)`).filter(
            (control) => control !== jump && !control.closest('.mk_messages'),
        );
        const covered = {};
        for (const size of sizes(surface)) {
            for (const control of controls) {
                if (jump.contains(hit(control))) {
                    covered[control.className] = size;
                }
            }
        }
        expect(covered).toEqual({});
    });

    test(`the command list fits in a low ${surface}`, async () => {
        mockChat();
        const chat = await SURFACES[surface].mount();
        for (const files of [0, 3]) {
            await write(chat, { files });
            await click('.mk_composer textarea');
            await edit('/');
            await animationFrame();
            const cut = [];
            // The list is limited by the height of the window, so that is the one to test.
            for (const size of sizes(surface, [window.innerHeight])) {
                if (!isInside(queryFirst('.mk_slash_popover'), queryFirst(`.mk_${surface}`))) {
                    cut.push(size);
                }
            }
            expect(cut).toEqual([], { message: `the list fits with ${files} files` });
        }
    });
}

for (const surface of Object.keys(SURFACES)) {
    test(`a long draft never hides the conversation of a ${surface}`, async () => {
        mockChat();
        const chat = await SURFACES[surface].mount();
        // The record the chat is about takes a second line below the header of a window.
        chat.session.state.viewContext = {
            kind: 'record',
            model: 'account.move',
            id: 7,
            display_name: NUMBER,
        };
        await write(chat, { files: 8, lines: 12 });
        const hidden = [];
        for (const size of sizes(surface, [window.innerHeight])) {
            if (queryFirst('.mk_messages').getBoundingClientRect().height < 20) {
                hidden.push(size);
            }
        }
        expect(hidden).toEqual([]);
    });
}

test('the search keeps room to write next to its buttons in any column', async () => {
    mockChat();
    const chat = await mountChat();
    chat.state.searchOpen = true;
    await animationFrame();
    const faults = {};
    for (const query of ['Hello', 'Nothing like this']) {
        await click('.mk_search_input');
        await edit(query);
        await animationFrame();
        for (let width = 194; width <= Math.min(400, window.innerWidth); width++) {
            setColumn(width);
            if (queryFirst('.mk_search_input').clientWidth < 40) {
                faults.field = `up to ${width} px`;
            }
            const bar = queryFirst('.mk_search_bar');
            for (const item of queryAll('.mk_search_counter, .mk_search_bar button')) {
                if (!isInside(item, bar) || item.scrollWidth > item.offsetWidth) {
                    faults[item.className] = `up to ${width} px`;
                }
            }
        }
    }
    expect(faults).toEqual({});
});

test('a pill keeps its name when only its icon fits', async () => {
    mockChat();
    await mountWindow();
    await mountChat();
    setColumn(Math.min(360, window.innerWidth));
    expect('.mk_approval_pill').toHaveCount(2);
    for (const pill of queryAll('.mk_approval_pill, .mk_session_pill')) {
        // Unlike textContent, it leaves out what display: none takes from the name.
        expect(pill.innerText.trim()).not.toBe('', { message: pill.title });
    }
});

test('a narrow column shows the whole date and every action of a message', async () => {
    const at = '2026-12-24 10:00:00';
    mockChat({
        events: [
            { event_id: 1, kind: 'user_message', content: 'Ok', at },
            { event_id: 2, kind: 'text', content: 'Done', at },
        ],
    });
    await mountChat();
    expect('.mk_msg_time').toHaveCount(2);
    const cut = {};
    for (let width = 190; width <= Math.min(400, window.innerWidth); width++) {
        setColumn(width);
        const messages = queryFirst('.mk_messages').getBoundingClientRect();
        for (const item of queryAll('.mk_msg_time, .mk_msg_btn')) {
            const { left, right } = item.getBoundingClientRect();
            if (left < messages.left || right > messages.right) {
                cut[item.className] = `up to ${width} px`;
            }
        }
    }
    expect(cut).toEqual({});
});

for (const [kind, preview] of Object.entries(PREVIEWS)) {
    test(`an approval shows the whole record name: ${kind}`, async () => {
        const ask = {
            call_id: 'a1',
            text: `About ${NUMBER}`,
            resolution: 'yesno',
            preview: { kind, model_label: 'Invoice', ...preview },
        };
        mockChat({
            state: 'waiting',
            pending_ask: { kind: 'approval', ...ask },
            events: [{ event_id: 1, kind: 'ask_user', ...ask }],
        });
        await mountWindow();
        expect('.mk_ask_preview').toHaveText(new RegExp(NUMBER));
        expect(cutOff(queryFirst('.mk_ask_card'))).toEqual([]);
        await mountChat();
        const card = queryFirst('.mk_main .mk_ask_card');
        for (const width of [194, 360, 500]) {
            setColumn(Math.min(width, window.innerWidth));
            expect(cutOff(card)).toEqual([], { message: `nothing is hidden at ${width} px` });
        }
    });
}

test('the copy button never covers the code, with or without a language', async () => {
    const line = '0123456789'.repeat(20);
    const content = `\`\`\`\n${line}\n\`\`\`\n\n\`\`\`python\n${line}\n\`\`\``;
    mockChat({ events: [{ event_id: 1, kind: 'text', content }] });
    await mountWindow();
    await mountChat();
    expect('.mk_code_copy').toHaveCount(4);
    for (const button of queryAll('.mk_code_copy')) {
        const code = button.closest('pre').querySelector('code');
        expect(code.scrollWidth).toBeGreaterThan(code.clientWidth);
        expect(button.getBoundingClientRect().bottom).toBeLessThan(
            code.getBoundingClientRect().top,
        );
    }
});

test('the usage panel fits in the screen and in the window', async () => {
    mockChat();
    await mountWindow();
    await click('.mk_window .mk_usage_meter');
    await animationFrame();
    expect(isInside(queryFirst('.mk_usage_pop'), queryFirst('.mk_window'))).toBe(true);
    await mountChat();
    await click('.mk_main .mk_usage_meter');
    await animationFrame();
    expect(isInside(queryFirst('.mk_main .mk_usage_pop'), getFixture())).toBe(true);
});
