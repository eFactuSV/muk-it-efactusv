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
    await mountWithCleanup(ChatWindow, {
        props: {
            sessionId: 7,
            minimized: false,
            onClose: () => expect.step('close'),
            onToggleMinimized: () => expect.step('toggle'),
        },
    });
}

async function mountChat() {
    await mountWithCleanup(AIChat, { props: {} });
    // Without the styles of the theme every measure below would be meaningless.
    const styles = getComputedStyle(queryFirst('.mk_chat'));
    expect(styles.getPropertyValue('--ef-hit')).not.toBe('');
}

/** Give the conversation a width, as the sidebar and the artifacts panel do. */
function setColumn(width) {
    const main = queryFirst('.mk_main');
    main.style.cssText = `flex: 0 0 ${width}px !important; min-width: 0`;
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

/** List the controls of a composer that are covered, overlap another or stick out. */
function composerFaults(composer) {
    const nameOf = (control) => control.className.match(/mk_\w+/g).pop();
    const controls = [...composer.querySelectorAll('button, label')];
    return controls.flatMap((control, index) => [
        ...(control.contains(hit(control)) ? [] : [`${nameOf(control)} gets no click`]),
        ...(isInside(control, composer) ? [] : [`${nameOf(control)} sticks out`]),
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
