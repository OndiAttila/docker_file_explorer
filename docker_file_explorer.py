#!/usr/bin/python3

import curses
from curses import textpad
import time
import subprocess
import re
import os

##################
# do_flash
##################
def do_flash(wnd, msg, wait_secs=None):
    if (wait_secs is None):
        wait_secs = 0.3
    
    wnd.addstr(0, 0, msg)
    wnd.refresh()
    time.sleep(wait_secs)
    wnd.addstr(0, 0, " " * len(msg))  # clear
    wnd.refresh()

##################
# process_ls_list
##################
def process_ls_list(cmd_lst, err_handler_fn, debug_print_fn=None):
    result = subprocess.run(cmd_lst, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
#    debug_print_fn(result.stderr.decode('utf-8'))
    result_str = result.stdout.decode('utf-8')

    file_list = []
    for l in result_str.split("\n"):
        if (len(l) == 0 or l.startswith("total")):
            continue
        try:
            curr_idx = 0
            sp_idx = l.index(" ", curr_idx)
#            rights = l[ curr_idx : sp_idx ]
#            debug_print_fn(rights) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            # TODO: 'c'-type files have two numbers at inodes place, handle this
            sp_idx = l.index(" ", curr_idx)
#            inodes = l[ curr_idx : sp_idx ]
#            debug_print_fn(inodes) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            user = l[ curr_idx : sp_idx ]
#            debug_print_fn(user) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            group = l[ curr_idx : sp_idx ]
#            debug_print_fn(group) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            size = l[ curr_idx : sp_idx ]
#            debug_print_fn(size) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            month = l[ curr_idx : sp_idx ]
#            debug_print_fn(month) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            day = l[ curr_idx : sp_idx ]
#            debug_print_fn(day) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            time_or_year = l[ curr_idx : sp_idx ]
#            debug_print_fn(time_or_year) if (debug_print_fn is not None)

            while (len(l) >= sp_idx+2 and l[sp_idx+1] == ' '):
              sp_idx += 1
            curr_idx = sp_idx + 1

            attribs = l[ : curr_idx ]
            filename = l[ curr_idx : ]
            extra = ""
            if (len(filename) > 1):
                last_ch = filename[ len(filename)-1 ]
                if last_ch == '*' or last_ch == '/':
                    extra = last_ch
                    filename = filename[ : len(filename)-1 ]
            try:
                link_idx = filename.index(" -> ")
                extra = filename[ link_idx : ] + extra
                filename = filename[ : link_idx]
            except ValueError:
                pass
                
#            debug_print_fn(attribs) if (debug_print_fn is not None)
#            debug_print_fn(filename) if (debug_print_fn is not None)

            if (filename == "."):
                continue

            file_list.append((attribs, filename, extra))
        except ValueError as e:
            err_handler_fn(e)
            continue
    return file_list

##################
# display_file_list
##################
def display_file_list(wnd, file_list, title, list_start_idx, virt_cursor_idx, debug_print_fn=None):
    max_y = wnd.getmaxyx()[0] - 1  # account for end border
    max_x = wnd.getmaxyx()[1] - 1  # account for end border

    wnd.clear()
    wnd.box()

    wnd.addnstr(0, 3, title, max_x-3)
#    wnd.addnstr(0, 3, title, len(title))

    if (len(file_list) == 0):
        return

    if (list_start_idx < 0):
        list_start_idx = 0
    elif (list_start_idx >= len(file_list)):
        list_start_idx = len(file_list)-1

    list_curr_idx = -1
    for l in file_list:
        list_curr_idx += 1
        if (list_curr_idx < list_start_idx):
            continue
        elif (list_curr_idx+1 >= list_start_idx + max_y):
            break

        virt_line_idx = list_curr_idx - list_start_idx

        (attribs, filename, extra) = l
        curr_x = 1  # account for begin border
        do_cont = True

        if (curr_x >= max_x):
            do_cont = False

        if (do_cont):
#          try:
            wnd.addnstr(virt_line_idx+1, curr_x, attribs, max_x-curr_x)
            curr_x += len(attribs)
#          except:
#            #raise RuntimeError(f"virt_line_idx: {virt_line_idx}; curr_x: {curr_x}; attribs: '{attribs}'; max_x-curr_x: {max_x-curr_x};; max_y: {max_y}; max_x: {max_x}")
#            pass
        if (curr_x >= max_x):
            do_cont = False

        if (do_cont):
            # TODO: handle links (attribs[0] == 'l') properly (must check pointed-to file being a directory)
            font_attrib = (curses.A_UNDERLINE if (attribs[0] == 'd') else curses.A_NORMAL)
#            debug_print_fn(f"virt_line_idx: {virt_line_idx}; virt_cursor_idx: {virt_cursor_idx}") if (debug_print_fn is not None)
            if (virt_cursor_idx >= 0 and virt_line_idx == virt_cursor_idx):
#                font_attrib |= curses.A_BOLD
                font_attrib |= curses.A_STANDOUT
            wnd.addnstr(virt_line_idx+1, curr_x, filename, max_x-curr_x, font_attrib)
            curr_x += len(filename)
        if (curr_x >= max_x):
            do_cont = False

        if (do_cont):
            wnd.addnstr(virt_line_idx+1, curr_x, extra, max_x-curr_x)
            curr_x += len(extra)
        if (curr_x >= max_x):
            do_cont = False

##################
# get_current_file_item
##################
def get_current_file_item(file_list, list_start_idx, virt_cursor_idx, debug_print_fn=None):
    if (len(file_list) == 0):
        return None

    if (list_start_idx < 0):
        list_start_idx = 0
    elif (list_start_idx >= len(file_list)):
        list_start_idx = len(file_list)-1

    list_idx = list_start_idx + virt_cursor_idx
    
    if (list_idx < 0 or list_idx >= len(file_list)):
        return None

    (attribs, filename, extra) = file_list[list_idx]

    return filename

##################
# process_ps_list
##################
def process_ps_list(cmd_lst, err_handler_fn, debug_print_fn=None):
    result = subprocess.run(cmd_lst, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    result_str = result.stdout.decode('utf-8')

    container_list = []

    for l in result_str.split("\n"):
        if (len(l) == 0 or l.startswith("NAMES")):
            continue
        try:
            curr_idx = 0
            sp_idx = l.index(" ", curr_idx)
#            container_name = l[ curr_idx : sp_idx ]
#            debug_print_fn(container_name) if (debug_print_fn is not None)

            container_name = l[ : sp_idx ]
            attribs = l[ sp_idx : ]

#            debug_print_fn(container_name) if (debug_print_fn is not None)
#            debug_print_fn(attribs) if (debug_print_fn is not None)

            while len(l) >= sp_idx+2 and l[sp_idx+1] == ' ':
              sp_idx += 1
            curr_idx = sp_idx + 1

            sp_idx = l.index(" ", curr_idx)
#            container_id = l[ curr_idx : sp_idx ]
#            debug_print_fn(container_id) if (debug_print_fn is not None)

            while len(l) >= sp_idx+2 and l[sp_idx+1] == ' ':
              sp_idx += 1
            curr_idx = sp_idx + 1

#            image_name = l[ curr_idx : ]
#            debug_print_fn(image_name) if (debug_print_fn is not None)

            container_list.append((container_name, attribs))
        except ValueError as e:
            err_handler_fn(e)
            continue
    return container_list

##################
# display_container_list
##################
def display_container_list(wnd, container_list, title, list_start_idx, virt_cursor_idx, debug_print_fn=None):
    max_y = wnd.getmaxyx()[0] - 1  # account for end border
    max_x = wnd.getmaxyx()[1] - 1  # account for end border

    wnd.clear()
    wnd.box()

    wnd.addnstr(0, 3, title, max_x-3)
#    wnd.addnstr(0, 3, title, len(title))

    if (len(container_list) == 0):
        return

    if (list_start_idx < 0):
        list_start_idx = 0
    elif (list_start_idx >= len(container_list)):
        list_start_idx = len(container_list)-1

    list_curr_idx = -1
    for l in container_list:
        list_curr_idx += 1
        if (list_curr_idx < list_start_idx):
            continue
        elif (list_curr_idx+1 >= list_start_idx + max_y):
            break

        virt_line_idx = list_curr_idx - list_start_idx

        (container_name, attribs) = l
        curr_x = 1  # account for begin border
        do_cont = True

        if (curr_x >= max_x):
            do_cont = False

        if (do_cont):
            font_attrib = curses.A_UNDERLINE
            if (virt_cursor_idx >= 0 and virt_line_idx == virt_cursor_idx):
#                font_attrib |= curses.A_BOLD
#                font_attrib |= curses.A_STANDOUT
                font_attrib |= curses.A_REVERSE
            wnd.addnstr(virt_line_idx+1, curr_x, container_name, max_x-curr_x, font_attrib)
            curr_x += len(container_name)
        if (curr_x >= max_x):
            do_cont = False

        if (do_cont):
            wnd.addnstr(virt_line_idx+1, curr_x, attribs, max_x-curr_x)
            curr_x += len(attribs)
        if (curr_x >= max_x):
            do_cont = False

##################
# get_current_container_item
##################
def get_current_container_item(container_list, list_start_idx, virt_cursor_idx, debug_print_fn=None):
    if (len(container_list) == 0):
        return None

    if (list_start_idx < 0):
        list_start_idx = 0
    elif (list_start_idx >= len(container_list)):
        list_start_idx = len(container_list)-1

    list_idx = list_start_idx + virt_cursor_idx
    
    if (list_idx < 0 or list_idx >= len(container_list)):
        return None

    (container_name, attribs) = container_list[list_idx]

    return container_name

##################
# input_loop_edit_pane
##################
def input_loop_edit_pane(wnd, initial_text, debug_print_fn=None):
    input_str = initial_text

    max_x = wnd.getmaxyx()[1]
    wnd.addstr(1, 2, " "*(max_x-4))
    wnd.addnstr(1, 2, input_str, max_x-4)

    while True:
        wnd.refresh()

        # input
        key = wnd.getch()  # pauses execution until a key is pressed

        if (key == 27):  # ESC or ALT
            # Don't wait for another key
            # If it was ALT then curses has already sent the other key
            # otherwise -1 is sent (ESC)
            wnd.nodelay(True)
            next_key = wnd.getch()
            if (next_key == -1):
                # ESC was pressed
                return ""
            else:
                # ALT + ?? was presses
                pass
            # Return to delay
            wnd.nodelay(False)
        elif (key == ord('\n')):
            return input_str
        elif (key == curses.KEY_BACKSPACE or key == 127):
            if (len(input_str) > 0):
                input_str = input_str[ : len(input_str)-1 ]
            wnd.addstr(1, 2, " "*(max_x-4))
            wnd.addnstr(1, 2, input_str, max_x-4)
        else:
#            debug_print_fn(f"key: {int(key)}") if (debug_print_fn is not None) else None
            input_str += chr(key)
            wnd.addnstr(1, 2, input_str, max_x-4)

##################
# copy_file_to_container
##################
def copy_file_to_container(orig_filepath, container_name, docker_curr_dir, dest_filepath):
    if (len(orig_filepath) == 0 or len(dest_filepath) == 0):
        return

    tmp_dest_path = (f"{docker_curr_dir}/{dest_filepath}"
        if dest_filepath[0] != '/'
        else dest_filepath)
    cmd = ["docker", "cp", orig_filepath, f"{container_name}:{tmp_dest_path}"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE)
    result_str = result.stdout.decode('utf-8')

##################
# copy_file_from_container
##################
def copy_file_from_container(container_name, docker_curr_dir, orig_filename, dest_filepath):
    if (len(orig_filename) == 0 or len(dest_filepath) == 0):
        return

    cmd = ["docker", "cp", f"{container_name}:{docker_curr_dir}/{orig_filename}", dest_filepath]
    result = subprocess.run(cmd, stdout=subprocess.PIPE)
    result_str = result.stdout.decode('utf-8')

##################
# main
##################
def main(stdscr):
    # terminal color theming
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLUE)
    curses.init_pair(2, curses.COLOR_YELLOW, curses.COLOR_BLUE)
    curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLUE)

    # setup windows
    stdscr = curses.initscr()
    stdscr.clear()

    scr_maxy = stdscr.getmaxyx()[0]
    scr_maxx = stdscr.getmaxyx()[1]

    promptbar = stdscr.subwin(1, scr_maxx, scr_maxy-2, 0)
    promptbar.addstr(">>", curses.color_pair(2))

    left_pane = stdscr.subwin(scr_maxy-3, (int)(scr_maxx/2), 1, 0)
    left_pane.box()
    right_pane = stdscr.subwin(scr_maxy-3, (int)(scr_maxx/2), 1, (int)(scr_maxx/2))
    right_pane.box()

    cmd = ["pwd"]
    result = subprocess.run(cmd, stdout=subprocess.PIPE)
    os_curr_dir = result.stdout.decode('utf-8')
    if (len(os_curr_dir) > 0 and os_curr_dir[len(os_curr_dir)-1] == "\n"):
        os_curr_dir = os_curr_dir[ : len(os_curr_dir)-1 ]

    cmd = ["ls", "-laF"]
    os_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))

    cmd = ["docker", "ps", "--format", "table {{.Names}}\t{{.ID}}\t{{.Image}}"]
    # TODO: display default container user (result of "whoami")
    docker_container_list = process_ps_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))

    active_pane = left_pane
    left_virt_cursor_idx = 0
    right_virt_cursor_idx = 0
    os_file_list_start_idx = 0
    docker_container_list_start_idx = 0
    current_docker_container = None
    docker_curr_dir = None
    docker_file_list = None
    docker_file_list_start_idx = 0

    # input loop
    while True:
        display_file_list(left_pane, os_file_list, f"[ {os_curr_dir} ]", os_file_list_start_idx, (left_virt_cursor_idx if (active_pane == left_pane) else -1), lambda msg: do_flash(stdscr, msg, 3.0))
        if (current_docker_container is None):
            display_container_list(right_pane, docker_container_list, "[ running containers ]", docker_container_list_start_idx, (right_virt_cursor_idx if (active_pane == right_pane) else -1), lambda msg: do_flash(stdscr, msg, 3.0))
        else:
            # TODO: display docker container user in header
            display_file_list(right_pane, docker_file_list, f"[ {current_docker_container}: {docker_curr_dir} ]", docker_file_list_start_idx, (right_virt_cursor_idx if (active_pane == right_pane) else -1), lambda msg: do_flash(stdscr, msg, 3.0))

        # draw
        promptbar.refresh()
        left_pane.refresh()
        right_pane.refresh()
            

#        # flash
#        do_flash(stdscr, " ***FLASH*** ")

        # input
        key = stdscr.getch()  # pauses execution until a key is pressed

        if (key == ord('q')):  # exit
            break
        elif (key == curses.KEY_UP):
            if (active_pane == left_pane):
                left_virt_cursor_idx -= 1  # provisional change
                max_y = left_pane.getmaxyx()[0] - 1  # account for end border
                if (os_file_list_start_idx > 0 and left_virt_cursor_idx < os_file_list_start_idx):
                    left_virt_cursor_idx += 1  # undo provisional change
                    os_file_list_start_idx -= 1  # move list instead (opposite direction)
                    os_file_list_start_idx = max(0, os_file_list_start_idx)
                left_virt_cursor_idx = max(0, left_virt_cursor_idx)
            else:
                right_virt_cursor_idx -= 1  # provisional change
                if (current_docker_container is None):
                    if (docker_container_list_start_idx > 0 and right_virt_cursor_idx < 0):
                        right_virt_cursor_idx += 1  # undo provisional change
                        docker_container_list_start_idx -= 1  # move list instead (opposite direction)
                        docker_container_list_start_idx = max(0, docker_container_list_start_idx)
                else:
                    if (docker_file_list_start_idx > 0 and right_virt_cursor_idx < 0):
                        right_virt_cursor_idx += 1  # undo provisional change
                        docker_file_list_start_idx -= 1  # move list instead (opposite direction)
                        docker_file_list_start_idx = max(0, docker_file_list_start_idx)
                right_virt_cursor_idx = max(0, right_virt_cursor_idx)
        elif (key == curses.KEY_DOWN):
            if (active_pane == left_pane):
                left_virt_cursor_idx += 1  # provisional change
#                do_flash(stdscr, f"os_file_list len: {len(os_file_list)}; left_virt_cursor_idx: {left_virt_cursor_idx}; min: {min(len(os_file_list), left_virt_cursor_idx)}", 1.0)
                max_y = left_pane.getmaxyx()[0] - 1  # account for end border
                if (left_virt_cursor_idx+1 >= max_y):
                    left_virt_cursor_idx -= 1  # undo provisional change
                    os_file_list_start_idx += 1  # move list instead (opposite direction)
                    os_file_list_start_idx = min(len(os_file_list)-(max_y-1), os_file_list_start_idx)
                left_virt_cursor_idx = min(len(os_file_list)-1, left_virt_cursor_idx)
            else:
                right_virt_cursor_idx += 1  # provisional change
                if (current_docker_container is None):
                    max_y = right_pane.getmaxyx()[0] - 1  # account for end border
                    if (right_virt_cursor_idx+1 >= max_y):
                        right_virt_cursor_idx -= 1  # undo provisional change
                        docker_container_list_start_idx += 1  # move list instead (opposite direction)
                        docker_container_list_start_idx = min(len(docker_container_list)-(max_y-1), docker_container_list_start_idx)
                    right_virt_cursor_idx = min(len(docker_container_list)-1, right_virt_cursor_idx)
                else:
                    max_y = right_pane.getmaxyx()[0] - 1  # account for end border
                    if (right_virt_cursor_idx+1 >= max_y):
                        right_virt_cursor_idx -= 1  # undo provisional change
                        docker_file_list_start_idx += 1  # move list instead (opposite direction)
                        docker_file_list_start_idx = min(len(docker_file_list)-(max_y-1), docker_file_list_start_idx)
                    right_virt_cursor_idx = min(len(docker_file_list)-1, right_virt_cursor_idx)
        elif (key == ord('\t')):
            if (active_pane == left_pane):
                active_pane = right_pane
            else:
                active_pane = left_pane
        elif (key == ord('\n')):
            if (active_pane == left_pane):
                try:
                    curr_file_item = get_current_file_item(os_file_list, os_file_list_start_idx, left_virt_cursor_idx)
#                    do_flash(stdscr, f"os_curr_dir: {os_curr_dir}; curr_file_item: {curr_file_item}", 3.0)
                    os.chdir(os_curr_dir + ("/" if (not os_curr_dir.endswith('/')) else "") + curr_file_item)

                    cmd = ["pwd"]
                    result = subprocess.run(cmd, stdout=subprocess.PIPE)
                    tmp_os_curr_dir = result.stdout.decode('utf-8')
                    if (len(tmp_os_curr_dir) > 0 and tmp_os_curr_dir[len(tmp_os_curr_dir)-1] == "\n"):
                        tmp_os_curr_dir = tmp_os_curr_dir[ : len(tmp_os_curr_dir)-1 ]
#                    do_flash(stdscr, f"tmp_os_curr_dir: {tmp_os_curr_dir}", 3.0)

                    cmd = ["ls", "-laF"]
                    tmp_os_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))

                    os_curr_dir = tmp_os_curr_dir
                    os_file_list = tmp_os_file_list
                    os_file_list_start_idx = 0
                    left_virt_cursor_idx = 0

                    tmp_os_file_list = None
                except NotADirectoryError:
                    pass
            else:
                if (current_docker_container is None):
                    # TODO: allow select docker container user
                    curr_container_item = get_current_container_item(docker_container_list, docker_container_list_start_idx, right_virt_cursor_idx)
#                    do_flash(stdscr, f"curr_container_item: {curr_container_item}", 3.0)
                    
                    cmd = ["docker", "exec", curr_container_item, "pwd"]
#                    cmd = ["docker", "exec", "-u", "ubuntu", curr_container_item, "pwd"]
                    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
#                    do_flash(stdscr, result.stderr.decode('utf-8'), 5.0)
                    tmp_docker_curr_dir = result.stdout.decode('utf-8')
                    if (len(tmp_docker_curr_dir) > 0 and tmp_docker_curr_dir[len(tmp_docker_curr_dir)-1] == "\n"):
                        tmp_docker_curr_dir = tmp_docker_curr_dir[ : len(tmp_docker_curr_dir)-1 ]

                    cmd = ["docker", "exec", curr_container_item, "sh", "-c", f"cd '{tmp_docker_curr_dir}' && ls -laF"]
#                    cmd = ["docker", "exec", "-u", "ubuntu", curr_container_item, "sh", "-c", f"cd '{tmp_docker_curr_dir}' && ls -laF"]
                    tmp_docker_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))
                    
                    current_docker_container = curr_container_item
                    docker_curr_dir = tmp_docker_curr_dir
                    docker_file_list = tmp_docker_file_list
                    docker_file_list_start_idx = 0
                    right_virt_cursor_idx = 0
                    
                    tmp_docker_file_list = None
                else:
                    curr_file_item = get_current_file_item(docker_file_list, docker_file_list_start_idx, right_virt_cursor_idx)
#                    do_flash(stdscr, f"docker_curr_dir: {docker_curr_dir}; curr_file_item: {curr_file_item}", 3.0)
                    tmp_docker_curr_dir = docker_curr_dir + ("/" if (not docker_curr_dir.endswith('/')) else "") + curr_file_item

                    cmd = ["docker", "exec", current_docker_container, "sh", "-c", f"cd {tmp_docker_curr_dir} && pwd"]
#                    cmd = ["docker", "exec", "-u", "ubuntu", current_docker_container, "sh", "-c", f"cd {tmp_docker_curr_dir} && pwd"]
                    result = subprocess.run(cmd, stdout=subprocess.PIPE)
                    tmp_docker_curr_dir = result.stdout.decode('utf-8')
                    if (len(tmp_docker_curr_dir) > 0 and tmp_docker_curr_dir[len(tmp_docker_curr_dir)-1] == "\n"):
                        tmp_docker_curr_dir = tmp_docker_curr_dir[ : len(tmp_docker_curr_dir)-1 ]
#                    do_flash(stdscr, f"tmp_docker_curr_dir: {tmp_docker_curr_dir}", 3.0)

                    cmd = ["docker", "exec", current_docker_container, "sh", "-c", f"cd {tmp_docker_curr_dir} && ls -laF"]
#                    cmd = ["docker", "exec", "-u", "ubuntu", current_docker_container, "sh", "-c", f"cd {tmp_docker_curr_dir} && ls -laF"]
                    tmp_docker_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))

                    docker_curr_dir = tmp_docker_curr_dir
                    docker_file_list = tmp_docker_file_list
                    docker_file_list_start_idx = 0
                    right_virt_cursor_idx = 0

                    tmp_docker_file_list = None
        elif (key == curses.KEY_PPAGE):
            # handle PG_UP
            if (active_pane == left_pane):
                if (left_virt_cursor_idx > 0):
                    left_virt_cursor_idx = 0
                else:
                    max_y = left_pane.getmaxyx()[0] - 1  # account for end border
                    os_file_list_start_idx -= max_y-1  # account for begin border
                    os_file_list_start_idx = max(0, os_file_list_start_idx)
            else:
                if (right_virt_cursor_idx > 0):
                    right_virt_cursor_idx = 0
                else:
                    if (current_docker_container is None):
                        max_y = right_pane.getmaxyx()[0] - 1  # account for end border
                        docker_container_list_start_idx -= max_y-1  # account for begin border
                        docker_container_list_start_idx = max(0, docker_container_list_start_idx)
                    else:
                        max_y = right_pane.getmaxyx()[0] - 1  # account for end border
                        docker_file_list_start_idx -= max_y-1  # account for begin border
                        docker_file_list_start_idx = max(0, docker_file_list_start_idx)
        elif (key == curses.KEY_NPAGE):
            # handle PG_DOWN
            if (active_pane == left_pane):
                max_y = left_pane.getmaxyx()[0] - 1  # account for end border
                if (left_virt_cursor_idx < max_y-2):
                    left_virt_cursor_idx = max_y-2  # account for begin border and 0-index
                    left_virt_cursor_idx = min(len(os_file_list)-1, left_virt_cursor_idx)
                else:
                    os_file_list_start_idx += max_y-1
                    os_file_list_start_idx = min(len(os_file_list)-(max_y-1), os_file_list_start_idx)
            else:
                max_y = right_pane.getmaxyx()[0] - 1  # account for end border
                if (right_virt_cursor_idx < max_y-2):
                    right_virt_cursor_idx = max_y-2  # account for begin border and 0-index
                    if (current_docker_container is None):
                        right_virt_cursor_idx = min(len(docker_container_list)-1, right_virt_cursor_idx)
                    else:
                        right_virt_cursor_idx = min(len(docker_file_list)-1, right_virt_cursor_idx)
                else:
                    if (current_docker_container is None):
                        docker_container_list_start_idx += max_y-1  # account for begin border
                        docker_container_list_start_idx = min(len(docker_container_list)-(max_y-1), docker_container_list_start_idx)
                    else:
                        docker_file_list_start_idx += max_y-1  # account for begin border
                        docker_file_list_start_idx = min(len(docker_file_list)-(max_y-1), docker_file_list_start_idx)
        elif (key == curses.KEY_F5):
            # handle file copy
            if (current_docker_container is not None):
                if (active_pane == left_pane):
                    orig_filename = get_current_file_item(os_file_list, os_file_list_start_idx, left_virt_cursor_idx)
                    orig_filepath = os_curr_dir + "/" + orig_filename
                    edit_accept_fn = lambda dest_filepath: copy_file_to_container(orig_filepath, current_docker_container, docker_curr_dir, dest_filepath)
                else:
                    orig_filename = get_current_file_item(docker_file_list, docker_file_list_start_idx, right_virt_cursor_idx)
                    edit_accept_fn = lambda dest_filepath: copy_file_from_container(current_docker_container, docker_curr_dir, orig_filename, dest_filepath)

                edit_input_pane = stdscr.subwin(3, scr_maxx-5*2, int(scr_maxy/2)-1, 5)
                edit_input_pane.box()
                edit_input_pane.refresh()

                dest_filepath = input_loop_edit_pane(edit_input_pane, orig_filename, lambda msg: do_flash(stdscr, msg, 3.0))
                if (len(dest_filepath) > 0):
                    edit_accept_fn(dest_filepath)

                edit_input_pane = None
                edit_textbox = None
                edit_accept_fn = None

                if (active_pane == left_pane):
                    # refresh right-pane (destination)
                    cmd = ["docker", "exec", curr_container_item, "sh", "-c", f"cd '{docker_curr_dir}' && ls -laF"]
#                    cmd = ["docker", "exec", "-u", "ubuntu", curr_container_item, "sh", "-c", f"cd '{tmp_docker_curr_dir}' && ls -laF"]
                    docker_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))
                else:
                    # refresh left-pane (destination)
                    cmd = ["ls", "-laF"]
                    os_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))
        elif (key == curses.KEY_F5):
            # TODO: handle file move (copy + check success + delete)
            pass
        elif (key == curses.KEY_F8):
            # handle file delete
            if (active_pane == left_pane):
                curr_file_item = get_current_file_item(os_file_list, os_file_list_start_idx, left_virt_cursor_idx)
                
                #TODO: ask for confirmation
                cmd = ["rm", "-f", curr_file_item]
                result = subprocess.run(cmd, stdout=subprocess.PIPE)

                # refresh pane
                cmd = ["ls", "-laF"]
                os_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))
            else:
                curr_file_item = get_current_file_item(docker_file_list, docker_file_list_start_idx, right_virt_cursor_idx)

                #TODO: ask for confirmation
                cmd = ["docker", "exec", curr_container_item, "sh", "-c", f"cd '{docker_curr_dir}' && rm -f '{curr_file_item}'"]
                result = subprocess.run(cmd, stdout=subprocess.PIPE)

                # refresh pane
                cmd = ["docker", "exec", curr_container_item, "sh", "-c", f"cd '{tmp_docker_curr_dir}' && ls -laF"]
#                cmd = ["docker", "exec", "-u", "ubuntu", curr_container_item, "sh", "-c", f"cd '{tmp_docker_curr_dir}' && ls -laF"]
                docker_file_list = process_ls_list(cmd, lambda e: do_flash(stdscr, str(e), 5.0), lambda msg: do_flash(stdscr, msg, 3.0))


    # shutdown
    stdscr.keypad(False)
    curses.echo()
    curses.endwin()

##################
# __main__
##################
curses.wrapper(main)
